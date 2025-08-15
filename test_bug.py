#!/usr/bin/env python3
"""
Test script to reproduce the KeyError: 'event' bug in langgraph_runtime_postgres

This script tests the exact conditions described in GitHub issue #5880:
- Call /threads/{thread_id}/runs/wait endpoint
- With stream_mode: "values"
- Triggers KeyError: 'event' in langgraph_runtime_postgres/ops.py:2876

Usage after LGP deployment:
  python test_bug.py --url <your-deployment-url> --api-key <your-api-key>
"""

import asyncio
import argparse
import json
from langgraph_sdk import get_client


async def reproduce_bug(deployment_url: str, api_key: str):
    """
    Reproduces the KeyError: 'event' bug by calling the problematic endpoint
    
    Expected behavior: Returns graph results
    Actual behavior (with PostgreSQL runtime): 
    - Returns 200 status code
    - Empty response body
    - KeyError: 'event' in server logs
    """
    
    print(f"🔍 Testing deployment: {deployment_url}")
    print("📋 Reproducing GitHub issue #5880...")
    print("=" * 60)
    
    client = get_client(url=deployment_url, api_key=api_key)
    
    # Create a thread
    thread = await client.threads.create()
    thread_id = thread['thread_id']
    print(f"✅ Created thread: {thread_id}")
    
    # This is the exact call that triggers the bug
    try:
        print("🚀 Making runs/wait call with stream_mode='values'...")
        print("   This should trigger: KeyError: 'event' in langgraph_runtime_postgres")
        
        result = await client.runs.wait(
            thread_id=thread_id,
            assistant_id="data_agent",  # From langgraph.json
            input={
                "domain": "nike.com"  # From original issue
            },
            stream_mode=["values"]  # This triggers the bug
        )
        
        if result:
            print("✅ Got response:")
            print(json.dumps(result, indent=2))
        else:
            print("❌ BUG REPRODUCED: Got empty response with 200 status!")
            print("   Check server logs for: KeyError: 'event'")
            
    except Exception as e:
        print(f"❌ Error during request: {e}")
        print("   This might also indicate the bug if it's a timeout/connection issue")


def main():
    parser = argparse.ArgumentParser(description="Reproduce KeyError: 'event' bug")
    parser.add_argument("--url", required=True, help="LangGraph Platform deployment URL")
    parser.add_argument("--api-key", required=True, help="LangSmith API key")
    
    args = parser.parse_args()
    
    asyncio.run(reproduce_bug(args.url, args.api_key))


if __name__ == "__main__":
    main()