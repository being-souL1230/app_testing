#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Clixit Retailer App
Tests authentication, products, orders, dashboard, and profile APIs
"""

import requests
import json
import base64
from datetime import datetime
import sys
import os

# Get backend URL from frontend .env file
def get_backend_url():
    try:
        with open('./frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('EXPO_PUBLIC_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception as e:
        print(f"Error reading frontend .env: {e}")
        return None

BASE_URL = get_backend_url()
if not BASE_URL:
    print("Could not get backend URL from frontend/.env")
    sys.exit(1)

API_BASE = f"{BASE_URL}/api"
print(f"Testing backend at: {API_BASE}")

# Test data
TEST_MOBILE = "9876543210"
TEST_OTP = "123456"
TEST_SHOP_DATA = {
    "shop_name": "Fresh Mart Grocery",
    "category": "Grocery",
    "mobile": TEST_MOBILE,
    "address": "Shop 15, Green Valley Market, Sector 21, Gurgaon",
    "whatsapp": "9876543210",
    "opening_time": "08:00",
    "closing_time": "22:00"
}

# Global variables for test state
auth_token = None
retailer_id = None
product_ids = []
order_ids = []

def print_test_header(test_name):
    print(f"\n{'='*60}")
    print(f"🧪 {test_name}")
    print(f"{'='*60}")

def print_result(success, message, details=None):
    status = "✅" if success else "❌"
    print(f"{status} {message}")
    if details:
        print(f"   Details: {details}")

def make_request(method, endpoint, data=None, headers=None, params=None):
    """Make HTTP request with error handling"""
    url = f"{API_BASE}{endpoint}"
    
    if headers is None:
        headers = {}
    
    if auth_token and 'Authorization' not in headers:
        headers['Authorization'] = f"Bearer {auth_token}"
    
    try:
        if method.upper() == 'GET':
            response = requests.get(url, headers=headers, params=params, timeout=30)
        elif method.upper() == 'POST':
            if data is not None:
                headers['Content-Type'] = 'application/json'
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            else:
                response = requests.post(url, headers=headers, params=params, timeout=30)
        elif method.upper() == 'PUT':
            headers['Content-Type'] = 'application/json'
            response = requests.put(url, json=data, headers=headers, timeout=30)
        elif method.upper() == 'DELETE':
            response = requests.delete(url, headers=headers, timeout=30)
        else:
            return False, f"Unsupported method: {method}"
        
        return True, response
    except requests.exceptions.RequestException as e:
        return False, f"Request failed: {str(e)}"

def test_api_health():
    """Test if API is running"""
    print_test_header("API Health Check")
    
    success, response = make_request('GET', '/')
    if not success:
        print_result(False, "API health check failed", response)
        return False
    
    if response.status_code == 200:
        data = response.json()
        print_result(True, f"API is running: {data.get('message', 'OK')}")
        return True
    else:
        print_result(False, f"API returned status {response.status_code}")
        return False

def test_authentication_flow():
    """Test complete authentication flow"""
    global auth_token, retailer_id
    
    print_test_header("Authentication Flow Testing")
    
    # Test 1: Send OTP
    print("\n📱 Testing OTP Send...")
    success, response = make_request('POST', '/auth/send-otp', params={'mobile': TEST_MOBILE})
    
    if not success:
        print_result(False, "OTP send request failed", response)
        return False
    
    if response.status_code == 200:
        print_result(True, "OTP send successful")
    else:
        print_result(False, f"OTP send failed with status {response.status_code}")
        return False
    
    # Test 2: Verify OTP (new user)
    print("\n🔐 Testing OTP Verification (new user)...")
    otp_data = {"mobile": TEST_MOBILE, "otp": TEST_OTP}
    success, response = make_request('POST', '/auth/verify-otp', data=otp_data)
    
    if not success:
        print_result(False, "OTP verification request failed", response)
        return False
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success') and data.get('is_new_user'):
            print_result(True, "OTP verification successful - new user detected")
        else:
            print_result(False, "Unexpected OTP verification response", data)
            return False
    else:
        print_result(False, f"OTP verification failed with status {response.status_code}")
        return False
    
    # Test 3: Register new shop
    print("\n🏪 Testing Shop Registration...")
    success, response = make_request('POST', '/auth/register', data=TEST_SHOP_DATA)
    
    if not success:
        print_result(False, "Shop registration request failed", response)
        return False
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success') and data.get('token'):
            auth_token = data['token']
            retailer_id = data['retailer']['_id']
            print_result(True, f"Shop registration successful - Token received")
            print(f"   Retailer ID: {retailer_id}")
        else:
            print_result(False, "Registration response missing token", data)
            return False
    else:
        print_result(False, f"Shop registration failed with status {response.status_code}")
        return False
    
    # Test 4: Verify existing user login
    print("\n🔄 Testing Existing User Login...")
    success, response = make_request('POST', '/auth/verify-otp', data=otp_data)
    
    if not success:
        print_result(False, "Existing user login request failed", response)
        return False
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success') and not data.get('is_new_user') and data.get('token'):
            print_result(True, "Existing user login successful")
        else:
            print_result(False, "Unexpected existing user login response", data)
            return False
    else:
        print_result(False, f"Existing user login failed with status {response.status_code}")
        return False
    
    return True

def test_product_apis():
    """Test all product CRUD operations"""
    global product_ids
    
    print_test_header("Product CRUD API Testing")
    
    if not auth_token:
        print_result(False, "No auth token available for product testing")
        return False
    
    # Sample base64 image (small 1x1 pixel PNG)
    sample_image = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    
    # Test products to create
    test_products = [
        {
            "name": "Fresh Apples",
            "price": 120.0,
            "unit": "kg",
            "stock_quantity": 50,
            "in_stock": True,
            "image": sample_image
        },
        {
            "name": "Basmati Rice",
            "price": 80.0,
            "unit": "kg", 
            "stock_quantity": 25,
            "in_stock": True
        },
        {
            "name": "Fresh Milk",
            "price": 60.0,
            "unit": "liter",
            "stock_quantity": 20,
            "in_stock": True
        }
    ]
    
    # Test 1: Create products
    print("\n➕ Testing Product Creation...")
    for i, product in enumerate(test_products):
        success, response = make_request('POST', '/products', data=product)
        
        if not success:
            print_result(False, f"Product {i+1} creation request failed", response)
            return False
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('product'):
                product_id = data['product']['_id']
                product_ids.append(product_id)
                print_result(True, f"Product '{product['name']}' created successfully")
                print(f"   Product ID: {product_id}")
            else:
                print_result(False, f"Product creation response invalid", data)
                return False
        else:
            print_result(False, f"Product creation failed with status {response.status_code}")
            return False
    
    # Test 2: Get all products
    print("\n📋 Testing Get All Products...")
    success, response = make_request('GET', '/products')
    
    if not success:
        print_result(False, "Get products request failed", response)
        return False
    
    if response.status_code == 200:
        products = response.json()
        if isinstance(products, list) and len(products) >= 3:
            print_result(True, f"Retrieved {len(products)} products successfully")
        else:
            print_result(False, f"Expected at least 3 products, got {len(products) if isinstance(products, list) else 'invalid response'}")
            return False
    else:
        print_result(False, f"Get products failed with status {response.status_code}")
        return False
    
    # Test 3: Get single product
    if product_ids:
        print("\n🔍 Testing Get Single Product...")
        success, response = make_request('GET', f'/products/{product_ids[0]}')
        
        if not success:
            print_result(False, "Get single product request failed", response)
            return False
        
        if response.status_code == 200:
            product = response.json()
            if product.get('_id') == product_ids[0]:
                print_result(True, f"Retrieved product '{product.get('name')}' successfully")
            else:
                print_result(False, "Product ID mismatch in response")
                return False
        else:
            print_result(False, f"Get single product failed with status {response.status_code}")
            return False
    
    # Test 4: Update product
    if product_ids:
        print("\n✏️ Testing Product Update...")
        update_data = {
            "price": 130.0,
            "stock_quantity": 45,
            "in_stock": True
        }
        
        success, response = make_request('PUT', f'/products/{product_ids[0]}', data=update_data)
        
        if not success:
            print_result(False, "Product update request failed", response)
            return False
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('product'):
                updated_product = data['product']
                if updated_product.get('price') == 130.0:
                    print_result(True, "Product updated successfully")
                else:
                    print_result(False, "Product update not reflected in response")
                    return False
            else:
                print_result(False, "Product update response invalid", data)
                return False
        else:
            print_result(False, f"Product update failed with status {response.status_code}")
            return False
    
    # Test 5: Delete product (delete the last one to keep some for orders)
    if len(product_ids) > 2:
        print("\n🗑️ Testing Product Deletion...")
        product_to_delete = product_ids.pop()  # Remove last product
        
        success, response = make_request('DELETE', f'/products/{product_to_delete}')
        
        if not success:
            print_result(False, "Product deletion request failed", response)
            return False
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print_result(True, "Product deleted successfully")
            else:
                print_result(False, "Product deletion response invalid", data)
                return False
        else:
            print_result(False, f"Product deletion failed with status {response.status_code}")
            return False
    
    return True

def test_order_apis():
    """Test order management APIs"""
    global order_ids
    
    print_test_header("Order Management API Testing")
    
    if not auth_token:
        print_result(False, "No auth token available for order testing")
        return False
    
    # Test 1: Create demo order
    print("\n📦 Testing Demo Order Creation...")
    success, response = make_request('POST', '/orders/demo')
    
    if not success:
        print_result(False, "Demo order creation request failed", response)
        return False
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success') and data.get('order'):
            order_id = data['order']['_id']
            order_ids.append(order_id)
            print_result(True, f"Demo order created successfully")
            print(f"   Order ID: {order_id}")
            print(f"   Total: ₹{data['order'].get('grand_total', 0)}")
        else:
            print_result(False, "Demo order creation response invalid", data)
            return False
    else:
        error_msg = ""
        try:
            error_data = response.json()
            error_msg = error_data.get('detail', '')
        except:
            pass
        print_result(False, f"Demo order creation failed with status {response.status_code}", error_msg)
        return False
    
    # Create a second demo order for testing
    success, response = make_request('POST', '/orders/demo')
    if success and response.status_code == 200:
        data = response.json()
        if data.get('success') and data.get('order'):
            order_ids.append(data['order']['_id'])
    
    # Test 2: Get all orders
    print("\n📋 Testing Get All Orders...")
    success, response = make_request('GET', '/orders')
    
    if not success:
        print_result(False, "Get orders request failed", response)
        return False
    
    if response.status_code == 200:
        orders = response.json()
        if isinstance(orders, list) and len(orders) >= 1:
            print_result(True, f"Retrieved {len(orders)} orders successfully")
        else:
            print_result(False, f"Expected at least 1 order, got {len(orders) if isinstance(orders, list) else 'invalid response'}")
            return False
    else:
        print_result(False, f"Get orders failed with status {response.status_code}")
        return False
    
    # Test 3: Get orders by status
    print("\n🔍 Testing Get Orders by Status...")
    success, response = make_request('GET', '/orders', params={'status': 'pending'})
    
    if not success:
        print_result(False, "Get orders by status request failed", response)
        return False
    
    if response.status_code == 200:
        orders = response.json()
        if isinstance(orders, list):
            print_result(True, f"Retrieved {len(orders)} pending orders")
        else:
            print_result(False, "Invalid response format for orders by status")
            return False
    else:
        print_result(False, f"Get orders by status failed with status {response.status_code}")
        return False
    
    # Test 4: Get single order
    if order_ids:
        print("\n🔍 Testing Get Single Order...")
        success, response = make_request('GET', f'/orders/{order_ids[0]}')
        
        if not success:
            print_result(False, "Get single order request failed", response)
            return False
        
        if response.status_code == 200:
            order = response.json()
            if order.get('_id') == order_ids[0]:
                print_result(True, f"Retrieved order successfully")
                print(f"   Customer: {order.get('customer_name')}")
                print(f"   Status: {order.get('status')}")
            else:
                print_result(False, "Order ID mismatch in response")
                return False
        else:
            print_result(False, f"Get single order failed with status {response.status_code}")
            return False
    
    # Test 5: Order status transitions
    if order_ids:
        print("\n🔄 Testing Order Status Transitions...")
        
        # Test status updates: pending -> accepted -> packed -> ready
        status_transitions = [
            ("accepted", "Order accepted by retailer"),
            ("packed", "Order packed and ready for pickup"),
            ("ready", "Order ready for delivery")
        ]
        
        for status, description in status_transitions:
            print(f"\n   Updating to '{status}'...")
            update_data = {"status": status}
            
            success, response = make_request('PUT', f'/orders/{order_ids[0]}/status', data=update_data)
            
            if not success:
                print_result(False, f"Order status update to '{status}' request failed", response)
                return False
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and data.get('order'):
                    updated_order = data['order']
                    if updated_order.get('status') == status:
                        print_result(True, f"Order status updated to '{status}'")
                    else:
                        print_result(False, f"Order status not updated correctly")
                        return False
                else:
                    print_result(False, f"Order status update response invalid", data)
                    return False
            else:
                print_result(False, f"Order status update failed with status {response.status_code}")
                return False
        
        # Test rejection with reason
        if len(order_ids) > 1:
            print(f"\n   Testing order rejection with reason...")
            reject_data = {
                "status": "rejected",
                "rejection_reason": "Items out of stock"
            }
            
            success, response = make_request('PUT', f'/orders/{order_ids[1]}/status', data=reject_data)
            
            if not success:
                print_result(False, "Order rejection request failed", response)
                return False
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and data.get('order'):
                    rejected_order = data['order']
                    if rejected_order.get('status') == 'rejected' and rejected_order.get('rejection_reason'):
                        print_result(True, "Order rejected with reason successfully")
                    else:
                        print_result(False, "Order rejection not processed correctly")
                        return False
                else:
                    print_result(False, "Order rejection response invalid", data)
                    return False
            else:
                print_result(False, f"Order rejection failed with status {response.status_code}")
                return False
    
    return True

def test_dashboard_api():
    """Test dashboard statistics API"""
    print_test_header("Dashboard Statistics API Testing")
    
    if not auth_token:
        print_result(False, "No auth token available for dashboard testing")
        return False
    
    print("\n📊 Testing Dashboard Stats...")
    success, response = make_request('GET', '/dashboard/stats')
    
    if not success:
        print_result(False, "Dashboard stats request failed", response)
        return False
    
    if response.status_code == 200:
        stats = response.json()
        
        # Verify expected fields
        expected_fields = [
            'pending', 'accepted', 'packed', 'completed',
            'total_orders_today', 'total_earnings_today', 'total_products'
        ]
        
        missing_fields = [field for field in expected_fields if field not in stats]
        
        if not missing_fields:
            print_result(True, "Dashboard stats retrieved successfully")
            print(f"   Total Orders Today: {stats.get('total_orders_today', 0)}")
            print(f"   Total Products: {stats.get('total_products', 0)}")
            print(f"   Pending Orders: {stats.get('pending', 0)}")
            print(f"   Earnings Today: ₹{stats.get('total_earnings_today', 0)}")
            
            # Verify data consistency
            if stats.get('total_products', 0) >= 2:  # We should have at least 2 products
                print_result(True, "Product count matches expected")
            else:
                print_result(False, f"Expected at least 2 products, got {stats.get('total_products', 0)}")
                return False
                
            return True
        else:
            print_result(False, f"Dashboard stats missing fields: {missing_fields}")
            return False
    else:
        print_result(False, f"Dashboard stats failed with status {response.status_code}")
        return False

def test_profile_apis():
    """Test retailer profile APIs"""
    print_test_header("Retailer Profile API Testing")
    
    if not auth_token:
        print_result(False, "No auth token available for profile testing")
        return False
    
    # Test 1: Get profile
    print("\n👤 Testing Get Profile...")
    success, response = make_request('GET', '/retailer/profile')
    
    if not success:
        print_result(False, "Get profile request failed", response)
        return False
    
    if response.status_code == 200:
        profile = response.json()
        if profile.get('shop_name') == TEST_SHOP_DATA['shop_name']:
            print_result(True, "Profile retrieved successfully")
            print(f"   Shop Name: {profile.get('shop_name')}")
            print(f"   Mobile: {profile.get('mobile')}")
            print(f"   Address: {profile.get('address')}")
        else:
            print_result(False, "Profile data doesn't match registration data")
            return False
    else:
        print_result(False, f"Get profile failed with status {response.status_code}")
        return False
    
    # Test 2: Update profile
    print("\n✏️ Testing Profile Update...")
    
    # Sample base64 image for shop
    shop_image = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    
    update_data = {
        "shop_name": "Fresh Mart Grocery Store",
        "opening_time": "07:00",
        "closing_time": "23:00",
        "shop_image": shop_image,
        "bank_account": "1234567890123456",
        "ifsc_code": "HDFC0001234",
        "upi_id": "freshmart@paytm"
    }
    
    success, response = make_request('PUT', '/retailer/profile', data=update_data)
    
    if not success:
        print_result(False, "Profile update request failed", response)
        return False
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success') and data.get('retailer'):
            updated_profile = data['retailer']
            if updated_profile.get('shop_name') == update_data['shop_name']:
                print_result(True, "Profile updated successfully")
                print(f"   Updated Shop Name: {updated_profile.get('shop_name')}")
                print(f"   Bank Account: {updated_profile.get('bank_account')}")
                print(f"   UPI ID: {updated_profile.get('upi_id')}")
            else:
                print_result(False, "Profile update not reflected in response")
                return False
        else:
            print_result(False, "Profile update response invalid", data)
            return False
    else:
        print_result(False, f"Profile update failed with status {response.status_code}")
        return False
    
    return True

def test_authentication_security():
    """Test authentication and authorization"""
    print_test_header("Authentication Security Testing")
    
    # Test 1: Access protected endpoint without token
    print("\n🔒 Testing Access Without Token...")
    success, response = make_request('GET', '/products', headers={'Authorization': ''})
    
    if not success:
        print_result(False, "Request without token failed to send", response)
        return False
    
    if response.status_code == 401:
        print_result(True, "Correctly rejected request without token (401)")
    else:
        print_result(False, f"Expected 401 for missing token, got {response.status_code}")
        return False
    
    # Test 2: Access with invalid token
    print("\n🔒 Testing Access With Invalid Token...")
    success, response = make_request('GET', '/products', headers={'Authorization': 'Bearer invalid-token-123'})
    
    if not success:
        print_result(False, "Request with invalid token failed to send", response)
        return False
    
    if response.status_code == 401:
        print_result(True, "Correctly rejected request with invalid token (401)")
    else:
        print_result(False, f"Expected 401 for invalid token, got {response.status_code}")
        return False
    
    return True

def run_all_tests():
    """Run all backend API tests"""
    print("🚀 Starting Clixit Retailer Backend API Tests")
    print(f"📅 Test Run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_results = {}
    
    # Test sequence as per requirements
    tests = [
        ("API Health", test_api_health),
        ("Authentication Flow", test_authentication_flow),
        ("Product APIs", test_product_apis),
        ("Order APIs", test_order_apis),
        ("Dashboard API", test_dashboard_api),
        ("Profile APIs", test_profile_apis),
        ("Authentication Security", test_authentication_security)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results[test_name] = result
            if not result:
                print(f"\n⚠️ Test '{test_name}' failed - stopping test sequence")
                break
        except Exception as e:
            print(f"\n💥 Test '{test_name}' crashed with error: {str(e)}")
            test_results[test_name] = False
            break
    
    # Print summary
    print_test_header("Test Results Summary")
    
    passed = sum(1 for result in test_results.values() if result)
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\n📊 Overall Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All backend API tests passed successfully!")
        return True
    else:
        print("⚠️ Some tests failed - check details above")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)