import json
import re
from typing import Dict, List, Optional, Any
import logging
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import torch
from q1.adapters.stt_client import transcribe_audio_sync
logger = logging.getLogger(__name__)
class LLMPIIExtractor:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self._load_model()
    def _load_model(self):
        try:
            logger.info(f"Loading Qwen2.5-7B-Instruct model from {self.model_path}")
            logger.info("Using 4-bit quantization for memory efficiency (~75% memory reduction)")
            # Configure 4-bit quantization
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,                      # Enable 4-bit loading
                bnb_4bit_quant_type="nf4",              # Use NF4 quantization
                bnb_4bit_compute_dtype=torch.float16,   # Compute in FP16
                bnb_4bit_use_double_quant=True,         # Double quantization for better compression
            )
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_path,
                trust_remote_code=True
            )
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                quantization_config=bnb_config,         # Use 4-bit quantization
                device_map="auto",                    # Explicitly use GPU 0
                trust_remote_code=True
            )
            
            logger.info("✓ Model loaded successfully with 4-bit quantization")
            logger.info(f"✓ Model device: {self.model.device}")
            
            # Log GPU memory usage if available
            if torch.cuda.is_available():
                allocated = torch.cuda.memory_allocated(0) / (1024**3)
                reserved = torch.cuda.memory_reserved(0) / (1024**3)
                logger.info(f"✓ GPU Memory Allocated: {allocated:.2f} GB")
                logger.info(f"✓ GPU Memory Reserved: {reserved:.2f} GB")
                
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def _create_extraction_prompt(self, ocr_text: str, account_name:str, account_number:str) -> str:
        prompt = prompt = f"""You are an AI assistant specialized in understanding OCR-extracted financial documents, especially gold loan documents and bank statements.

Your task is to extract PII details and gold loan-related information from messy OCR text and return clean, structured JSON.

Follow these rules:

1. Identify and extract:

   --- Basic Details ---
   - Bank / NBFC Name
   - Account Holder / Customer Name
   - Account Number (if available)
   - IFSC Code (if available)
   - Branch Name (if available)

   --- Gold Loan Specific Details ---
   - Loan Account Number (if available)
   - Loan Amount (sanctioned/disbursed)
   - Gold Weight (in grams, if available)
   - Gold Purity (carat, if available e.g. 22K)
   - Interest Rate (if available)
   - Loan Tenure (if available)
   - EMI Amount (if available)
   - Loan Start Date (if available)
   - Loan Maturity Date (if available)
   - LTV (Loan-to-Value ratio, if available)

   --- Optional ---
   - OD Limit (if available, else null)
   - Statement Period (from_date and to_date if available)

2. If {account_name} is provided (i.e. not null, None or ''), search for it in the OCR text:
   - If found → prioritize it as Customer Name
   - If not found → ignore and extract from OCR

3. If {account_number} is provided (i.e. not null, None or ''), search for it:
   - If found → prioritize it
   - If not found → extract from OCR

4. Handle OCR noise carefully:
   - Fix common OCR errors (O ↔ 0, I ↔ 1, etc.)
   - Normalize dates into consistent format (YYYY-MM-DD if possible)

5. If a field is missing or unclear, return null.

6. Output must be strictly valid JSON only.
   - Do NOT include explanations
   - Do NOT include transaction-level data

OCR Text:
{ocr_text[:3000]}

Return output in this exact JSON format:
{{
    "institution_name": "extracted bank/NBFC name or null",
    "customer_name": "extracted name or null",
    "account_number": "extracted account number or null",
    "loan_account_number": "extracted loan account number or null",
    "ifsc_code": "extracted IFSC code or null",
    "branch_name": "extracted branch name or null",

    "loan_details": {{
        "loan_amount": "extracted amount or null",
        "gold_weight_grams": "extracted weight or null",
        "gold_purity": "extracted purity or null",
        "interest_rate": "extracted rate or null",
        "loan_tenure": "extracted tenure or null",
        "emi_amount": "extracted EMI or null",
        "ltv_ratio": "extracted LTV or null",
        "loan_start_date": "extracted date or null",
        "loan_maturity_date": "extracted date or null"
    }},

    "OD_Limit": "extracted OD limit or null",

    "statement_period": {{
        "from_date": "extracted from date or null",
        "to_date": "extracted to date or null"
    }}
}}
"""
        return prompt

    def _extract_json_from_response(self, response: str) -> Optional[Dict[str, Any]]:
        try:
            # Remove <think> tags and their content
            response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)
            
            # Try to extract JSON from markdown code blocks first
            code_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if code_block_match:
                json_str = code_block_match.group(1)
                logger.debug(f"Found JSON in code block: {json_str[:200]}...")
                return json.loads(json_str)
            
            # Try to find JSON object in the response (between { and })
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                logger.debug(f"Found JSON object: {json_str[:200]}...")
                return json.loads(json_str)
            
            # If no JSON pattern found, try parsing the entire response
            logger.debug(f"Attempting to parse entire response as JSON")
            return json.loads(response.strip())
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM response: {str(e)}")
            logger.debug(f"Response was: {response[:500]}...")
            return None
        except Exception as e:
            logger.error(f"Unexpected error parsing JSON: {str(e)}")
            logger.debug(f"Response was: {response[:500]}...")
            return None
    def extract_pii(self, ocr_text: str, account_name: str, account_number: str) -> Dict[str, Any]:
        try:
            # Create the prompt
            prompt = self._create_extraction_prompt(ocr_text, account_name, account_number)
            
            # Prepare messages for chat format
            messages = [
                {"role": "system", "content": "You are a helpful AI assistant that extracts structured data from bank statements."},
                {"role": "user", "content": prompt}
            ]
            
            # Apply chat template
            text = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
            
            # Tokenize
            model_inputs = self.tokenizer([text], return_tensors="pt").to(self.model.device)
           
                    
            
            # Generate response
            logger.info("Generating with LLM (4-bit quantized)...")
            generated_ids = self.model.generate(
                **model_inputs,
                max_new_tokens=1500,
                # temperature=0.1,  # Low temperature for more deterministic output
                # do_sample=True,
                # top_p=0.9
            )
            
            # Decode response
            generated_ids = [
                output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
            ]
            response = self.tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
            # output_ids = generated_ids[0][len(model_inputs.input_ids[0]):].tolist() 
            
            # try:
            #     # rindex finding 151668 (<tool_call>)
            #     index = len(output_ids) - output_ids[::-1].index(151668)
            # except ValueError:
            #     index = 0
            # response = self.tokenizer.decode(output_ids[index:], skip_special_tokens=True).strip("\n")
            logger.info(f"response: {response}")
                    
            # Extract JSON from response
            # pii_data = self._extract_json_from_response(response)
        
            # if pii_data:
            #     logger.info("Successfully extracted PII data")
            #     return pii_data
            # else:
            #     logger.warning("Failed to extract valid JSON from LLM response")
            #     return self._get_empty_pii_structure()
                
        except Exception as e:
            logger.error(f"Error during PII extraction: {str(e)}", exc_info=True)
            return self._get_empty_pii_structure()
    
    def _get_empty_pii_structure(self) -> Dict[str, Any]:
        """Return empty PII structure with all fields as null"""
        return {
            "bank_name": None,
            "account_holder_name": None,
            "account_number": None,
            "ifsc_code": None,
            "branch_name": None,
            "OD_Limit": None,
            "statement_period": {
                "from_date": None,
                "to_date": None
            }
        }


# Global instance (will be initialized once)
_pii_extractor_instance = None


def get_pii_extractor(model_path: str) -> LLMPIIExtractor:
    global _pii_extractor_instance
    
    if _pii_extractor_instance is None:
        _pii_extractor_instance = LLMPIIExtractor(model_path)
    
    return _pii_extractor_instance


def extract_pii_from_statement(textract_blocks: List[Dict[str, Any]], model_path: str, account_name: str, account_number: str) -> Dict[str, Any]:
    all_text_lines = []
    for block in textract_blocks:
        if block.get('BlockType') == 'LINE':
            all_text_lines.append(block.get('Text', ''))
    
    full_text = '\n'.join(all_text_lines)
    
    logger.info(f"Extracting PII from {len(all_text_lines)} lines of OCR text...")
    
    extractor = get_pii_extractor(model_path)
    pii_data = extractor.extract_pii(full_text, account_name, account_number)
    
    return pii_data


def extract_pii_from_audio(
    audio_path: str,
    model_path: str,
    api_key: str,
    account_name: str = None,
    account_number: str = None,
    language: str = "en",
    sample_rate: int = 16000,
    encoding: str = "linear16",
) -> Dict[str, Any]:
    # Step 1: Speech-to-Text
    logger.info(f"Starting STT transcription for: {audio_path}")
    transcript = transcribe_audio_sync(
        audio_path=audio_path,
        api_key=api_key,
        language=language,
        sample_rate=sample_rate,
        encoding=encoding,
    )
    logger.info(f"STT transcript ({len(transcript)} chars): {transcript[:200]}...")

    # Step 2: PII extraction via LLM
    extractor = get_pii_extractor(model_path)
    return extractor.extract_pii(transcript, account_name, account_number)
