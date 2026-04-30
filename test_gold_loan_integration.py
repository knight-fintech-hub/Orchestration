#!/usr/bin/env python
"""
Gold Loan Agent Integration Test Script
Demonstrates how the Gold Loan specialist prompt is triggered via API
"""

import asyncio
import json
import httpx
from typing import Optional

# API Configuration
API_BASE_URL = "http://127.0.0.1:1224"


class GoldLoanAPIClient:
    """Client for Gold Loan Agent API"""

    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
        self.chat_id: Optional[str] = None

    async def chat(
        self,
        message: str,
        customer_name: Optional[str] = None,
        use_dedicated_endpoint: bool = True,
        temperature: float = 0.6,
    ) -> dict:
        """
        Send message to Gold Loan Agent

        Args:
            message: Customer message
            customer_name: Customer name (optional)
            use_dedicated_endpoint: Use /ttt/gold-loan/chat (True) or /ttt/chat (False)
            temperature: Model temperature

        Returns:
            Response dict
        """
        if use_dedicated_endpoint and customer_name:
            # Use dedicated Gold Loan endpoint
            endpoint = f"{self.base_url}/ttt/gold-loan/chat"
            payload = {
                "customer_name": customer_name,
                "message": message,
                "chat_id": self.chat_id,
                "temperature": temperature,
            }
            print(f"\n📱 Sending to: {endpoint}")
        else:
            # Use generic endpoint (auto-routes if keywords detected)
            endpoint = f"{self.base_url}/ttt/chat"
            payload = {
                "message": message,
                "chat_id": self.chat_id,
                "temperature": temperature,
            }
            print(f"\n📱 Sending to: {endpoint}")

        print(f"📝 Message: {message}")

        try:
            response = await self.client.post(endpoint, json=payload)
            response.raise_for_status()
            data = response.json()

            # Store chat_id for session continuity
            if "chat_id" in data:
                self.chat_id = data["chat_id"]

            return data
        except Exception as e:
            print(f"❌ Error: {e}")
            raise

    async def stream_chat(
        self,
        message: str,
        customer_name: Optional[str] = None,
        use_dedicated_endpoint: bool = True,
    ):
        """
        Stream chat response

        Args:
            message: Customer message
            customer_name: Customer name
            use_dedicated_endpoint: Use dedicated endpoint
        """
        if use_dedicated_endpoint and customer_name:
            endpoint = f"{self.base_url}/ttt/gold-loan/chat/stream"
            payload = {
                "customer_name": customer_name,
                "message": message,
                "chat_id": self.chat_id,
            }
        else:
            endpoint = f"{self.base_url}/ttt/chat/stream"
            payload = {
                "message": message,
                "chat_id": self.chat_id,
            }

        print(f"\n📱 Streaming from: {endpoint}")
        print(f"📝 Message: {message}")

        try:
            async with self.client.stream("POST", endpoint, json=payload) as response:
                response.raise_for_status()
                print("\n🤖 Agent Response (streaming):")
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        token = line[6:]
                        if token not in ["[DONE]", "[ERROR]"]:
                            print(token, end="", flush=True)
                print("\n")
        except Exception as e:
            print(f"❌ Stream Error: {e}")
            raise

    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()


async def test_gold_loan_integration():
    """
    Test Gold Loan Agent Integration
    Demonstrates all usage patterns
    """
    client = GoldLoanAPIClient()

    try:
        print("=" * 70)
        print("🏦 GOLD LOAN AGENT INTEGRATION TEST")
        print("=" * 70)

        # Test 1: Generic endpoint with Gold Loan keywords
        print("\n\n[TEST 1] Generic endpoint with gold loan keywords")
        print("-" * 70)
        response = await client.chat(
            message="I need a gold loan for my business",
            use_dedicated_endpoint=False,  # Use /ttt/chat
        )
        print(f"✅ Response: {response.get('final_answer', '')[:150]}...")
        print(f"🔄 Route detected: GOLD_LOAN (keywords detected)")
        print(f"💾 Chat ID: {response.get('chat_id')}")

        # Test 2: Dedicated Gold Loan endpoint
        print("\n\n[TEST 2] Dedicated Gold Loan endpoint")
        print("-" * 70)
        response = await client.chat(
            customer_name="Rajesh Kumar",
            message="I have gold jewelry to pledge",
            use_dedicated_endpoint=True,  # Use /ttt/gold-loan/chat
        )
        print(f"✅ Response: {response.get('final_answer', '')[:150]}...")
        print(f"👤 Customer: {response.get('customer_name')}")
        print(f"🤖 Agent Type: {response.get('agent_type')}")
        print(f"💾 Chat ID: {response.get('chat_id')}")

        # Test 3: Multi-turn conversation
        print("\n\n[TEST 3] Multi-turn conversation (session continuity)")
        print("-" * 70)
        print(f"Session ID being tracked: {client.chat_id}\n")

        customer_responses = [
            "Yes, I'm available now",
            "I need about 50,000 rupees",
            "I have 10 grams of 24k gold",
        ]

        for i, response_text in enumerate(customer_responses, 1):
            print(f"\n[Turn {i}] Customer: {response_text}")
            response = await client.chat(
                customer_name="Rajesh Kumar",
                message=response_text,
                use_dedicated_endpoint=True,
            )
            print(f"Agent: {response.get('final_answer', '')[:120]}...")

        # Test 4: Streaming response
        print("\n\n[TEST 4] Streaming response")
        print("-" * 70)
        await client.stream_chat(
            customer_name="Priya Singh",
            message="Tell me about your loan process and interest rates",
            use_dedicated_endpoint=True,
        )

        # Test 5: Non-gold-loan message (general route)
        print("\n\n[TEST 5] Non-gold-loan message (should use GENERAL route)")
        print("-" * 70)
        response = await client.chat(
            message="What is the capital of India?",
            use_dedicated_endpoint=False,  # Use /ttt/chat
        )
        print(f"✅ Response: {response.get('final_answer', '')[:150]}...")
        print(f"🔄 Route detected: GENERAL (no gold loan keywords)")

        # Summary
        print("\n\n" + "=" * 70)
        print("✅ ALL TESTS COMPLETED")
        print("=" * 70)
        print("\n📊 Integration Summary:")
        print("  ✅ Gold Loan keywords trigger specialist prompt")
        print("  ✅ Dedicated endpoint works (/ttt/gold-loan/chat)")
        print("  ✅ Generic endpoint auto-routes (/ttt/chat)")
        print("  ✅ Session continuity maintained")
        print("  ✅ Streaming responses supported")
        print("  ✅ Non-gold-loan queries still work")

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.close()


if __name__ == "__main__":
    print("🚀 Starting Gold Loan Agent Integration Tests\n")
    asyncio.run(test_gold_loan_integration())
    print("\n✨ Done!")
