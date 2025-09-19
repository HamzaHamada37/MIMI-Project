#!/usr/bin/env python3
"""
Test script for ML API endpoints
"""

import requests
import json

# Base URL
BASE_URL = "http://localhost:5000"

def test_login():
    """Login to get session"""
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    session = requests.Session()
    response = session.post(f"{BASE_URL}/login", data=login_data)
    
    if response.status_code == 200:
        print("✓ Login successful")
        return session
    else:
        print(f"✗ Login failed: {response.status_code}")
        return None

def test_groups_endpoint(session):
    """Test GET /api/ml/groups"""
    print("\nTesting GET /api/ml/groups...")
    
    response = session.get(f"{BASE_URL}/api/ml/groups")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Groups endpoint successful")
        print(f"  Total groups: {data['summary']['total_groups']}")
        print(f"  Total clients: {data['summary']['total_clients']}")
        print(f"  Total revenue: {data['summary']['total_revenue']:,.2f}")
        print(f"  Cities: {len(data['summary']['cities'])}")
        print(f"  Agencies: {len(data['summary']['agencies'])}")
        print(f"  Sectors: {len(data['summary']['sectors'])}")
        return data
    else:
        print(f"✗ Groups endpoint failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return None

def test_simulate_endpoint(session):
    """Test POST /api/ml/simulate"""
    print("\nTesting POST /api/ml/simulate...")
    
    # Example simulation payload
    payload = {
        "adjustments": [
            {
                "city": "TUNIS",
                "agency": "SIEGE",
                "sector": "TRANSPORT",
                "budget_multiplier": 1.2
            },
            {
                "city": "SFAX",
                "agency": "SFAX",
                "sector": "INDUSTRY",
                "budget_multiplier": 1.5
            }
        ],
        "margin": 0.20
    }
    
    response = session.post(
        f"{BASE_URL}/api/ml/simulate",
        json=payload,
        headers={'Content-Type': 'application/json'}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Simulate endpoint successful")
        print(f"  Total new budget: {data['summary']['total_new_budget']:,.2f}")
        print(f"  Total predicted revenue: {data['summary']['total_pred_revenue']:,.2f}")
        print(f"  Total predicted profit: {data['summary']['total_pred_profit']:,.2f}")
        print(f"  Total delta profit: {data['summary']['total_delta_profit']:,.2f}")
        print(f"  Adjustments applied: {data['summary']['adjustments_applied']}")
        
        # Show top 5 groups by delta profit
        groups = sorted(data['groups'], key=lambda x: x['delta_profit'], reverse=True)
        print(f"\n  Top 5 groups by profit improvement:")
        for i, group in enumerate(groups[:5]):
            print(f"    {i+1}. {group['city']}-{group['agency']}-{group['sector']}: "
                  f"Δ{group['delta_profit']:,.2f}")
        
        return data
    else:
        print(f"✗ Simulate endpoint failed: {response.status_code}")
        print(f"  Response: {response.text}")
        return None

def main():
    """Run all tests"""
    print("Testing ML API endpoints...")
    
    # Login
    session = test_login()
    if not session:
        return
    
    # Test groups endpoint
    groups_data = test_groups_endpoint(session)
    if not groups_data:
        return
    
    # Test simulate endpoint
    simulate_data = test_simulate_endpoint(session)
    if not simulate_data:
        return
    
    print("\n✓ All ML API tests passed!")

if __name__ == "__main__":
    main()
