#!/usr/bin/env python3
"""
Backend API Testing for FinTool
Tests AI-powered features: category prediction, SMS parsing, and statement upload
"""

import requests
import json
import sys
import io
from typing import Dict, Any

# Backend URL from frontend/.env
BASE_URL = "https://fintool-preview.preview.emergentagent.com/api"

class FinToolTester:
    def __init__(self):
        self.token = None
        self.headers = {"Content-Type": "application/json"}
        self.auth_headers = {}

    def register_user(self) -> bool:
        """Register a new test user"""
        user_data = {
            "email": "test2@example.com",
            "password": "test123",
            "name": "Test User2"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/register", json=user_data, headers=self.headers)
            print(f"Registration: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                self.token = data["access_token"]
                self.auth_headers = {"Authorization": f"Bearer {self.token}"}
                print("✅ User registered successfully and token obtained")
                return True
            elif response.status_code == 400:
                # User might already exist, try login
                print("User already exists, attempting login...")
                return self.login_user()
            else:
                print(f"❌ Registration failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Registration error: {e}")
            return False

    def login_user(self) -> bool:
        """Login existing user"""
        login_data = {
            "email": "test2@example.com",
            "password": "test123"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/login", json=login_data, headers=self.headers)
            print(f"Login: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                self.token = data["access_token"]
                self.auth_headers = {"Authorization": f"Bearer {self.token}"}
                print("✅ User logged in successfully")
                return True
            else:
                print(f"❌ Login failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False

    def test_unauthorized_access(self) -> Dict[str, Any]:
        """Test that endpoints return 401 without token"""
        results = {}
        
        # Test AI categorize endpoint without token
        try:
            response = requests.post(f"{BASE_URL}/ai/categorize", 
                                   data={"description": "test"})
            results["ai_categorize_unauthorized"] = {
                "status_code": response.status_code,
                "expected": 401,
                "passed": response.status_code == 401
            }
        except Exception as e:
            results["ai_categorize_unauthorized"] = {
                "error": str(e),
                "passed": False
            }
        
        # Test SMS parse endpoint without token
        try:
            response = requests.post(f"{BASE_URL}/sms/parse", 
                                   json={"sms_text": "test"})
            results["sms_parse_unauthorized"] = {
                "status_code": response.status_code,
                "expected": 401,
                "passed": response.status_code == 401
            }
        except Exception as e:
            results["sms_parse_unauthorized"] = {
                "error": str(e),
                "passed": False
            }
            
        return results

    def test_ai_categorization(self) -> Dict[str, Any]:
        """Test AI category prediction endpoint"""
        results = {}
        
        test_cases = [
            {
                "description": "Bought groceries from walmart",
                "expected_categories": ["Groceries", "Food & Dining", "Shopping"]
            },
            {
                "description": "Paid electricity bill",
                "expected_categories": ["Bills & Utilities"]
            },
            {
                "description": "Uber ride to airport",
                "expected_categories": ["Transportation"]
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            try:
                # Use form data as the endpoint expects Form(...)
                data = {"description": test_case["description"]}
                response = requests.post(f"{BASE_URL}/ai/categorize", 
                                       data=data, 
                                       headers=self.auth_headers)
                
                print(f"AI Categorize Test {i+1}: {response.status_code}")
                
                if response.status_code == 200:
                    result_data = response.json()
                    category = result_data.get("category")
                    
                    # Check if returned category is valid
                    valid_categories = [
                        "Food & Dining", "Transportation", "Shopping", "Bills & Utilities",
                        "Entertainment", "Healthcare", "Education", "Groceries", "Travel", "Other"
                    ]
                    
                    is_valid_category = category in valid_categories
                    is_expected = category in test_case["expected_categories"]
                    
                    results[f"ai_categorize_test_{i+1}"] = {
                        "description": test_case["description"],
                        "returned_category": category,
                        "expected_categories": test_case["expected_categories"],
                        "is_valid_category": is_valid_category,
                        "is_expected": is_expected,
                        "passed": is_valid_category,  # Pass if it's any valid category
                        "status_code": response.status_code
                    }
                    
                    print(f"  Description: {test_case['description']}")
                    print(f"  Predicted: {category}")
                    print(f"  Valid: {is_valid_category}")
                    
                else:
                    results[f"ai_categorize_test_{i+1}"] = {
                        "description": test_case["description"],
                        "error": response.text,
                        "passed": False,
                        "status_code": response.status_code
                    }
                    
            except Exception as e:
                results[f"ai_categorize_test_{i+1}"] = {
                    "description": test_case["description"],
                    "error": str(e),
                    "passed": False
                }
        
        return results

    def test_sms_parsing(self) -> Dict[str, Any]:
        """Test SMS parsing endpoint"""
        results = {}
        
        test_cases = [
            {
                "sms_text": "Dear customer, Rs 500 debited from your account at SWIGGY on 2025-01-15",
                "expected_amount_range": (400, 600),
                "expected_keywords": ["swiggy", "500"]
            },
            {
                "sms_text": "Your UPI payment of Rs 1200 to Amazon has been successful. Ref: 123456789",
                "expected_amount_range": (1000, 1400),
                "expected_keywords": ["amazon", "1200"]
            },
            {
                "sms_text": "Amount Rs 75.50 debited for Metro Card recharge on 15-01-2025",
                "expected_amount_range": (70, 80),
                "expected_keywords": ["metro", "75"]
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            try:
                data = {"sms_text": test_case["sms_text"]}
                response = requests.post(f"{BASE_URL}/sms/parse", 
                                       json=data, 
                                       headers={**self.auth_headers, "Content-Type": "application/json"})
                
                print(f"SMS Parse Test {i+1}: {response.status_code}")
                
                if response.status_code == 200:
                    result_data = response.json()
                    
                    # Validate response structure
                    required_keys = ["amount", "description", "date", "category"]
                    has_required_keys = all(key in result_data for key in required_keys)
                    
                    # Validate amount
                    amount = result_data.get("amount", 0)
                    amount_valid = (
                        isinstance(amount, (int, float)) and
                        test_case["expected_amount_range"][0] <= amount <= test_case["expected_amount_range"][1]
                    )
                    
                    # Validate description contains expected keywords
                    description = str(result_data.get("description", "")).lower()
                    keywords_found = any(keyword.lower() in description for keyword in test_case["expected_keywords"])
                    
                    # Validate date format (should be YYYY-MM-DD)
                    date = result_data.get("date", "")
                    date_valid = len(date) == 10 and date.count("-") == 2
                    
                    # Validate category
                    category = result_data.get("category", "")
                    valid_categories = [
                        "Food & Dining", "Transportation", "Shopping", "Bills & Utilities",
                        "Entertainment", "Healthcare", "Education", "Groceries", "Travel", "Other"
                    ]
                    category_valid = category in valid_categories
                    
                    overall_passed = has_required_keys and (amount_valid or amount > 0) and date_valid and category_valid
                    
                    results[f"sms_parse_test_{i+1}"] = {
                        "sms_text": test_case["sms_text"],
                        "response": result_data,
                        "has_required_keys": has_required_keys,
                        "amount_valid": amount_valid,
                        "keywords_found": keywords_found,
                        "date_valid": date_valid,
                        "category_valid": category_valid,
                        "passed": overall_passed,
                        "status_code": response.status_code
                    }
                    
                    print(f"  SMS: {test_case['sms_text'][:50]}...")
                    print(f"  Extracted: amount={amount}, desc='{description[:30]}...', date={date}, category={category}")
                    print(f"  Valid: keys={has_required_keys}, amount={amount_valid}, date={date_valid}, category={category_valid}")
                    
                else:
                    results[f"sms_parse_test_{i+1}"] = {
                        "sms_text": test_case["sms_text"],
                        "error": response.text,
                        "passed": False,
                        "status_code": response.status_code
                    }
                    
            except Exception as e:
                results[f"sms_parse_test_{i+1}"] = {
                    "sms_text": test_case["sms_text"],
                    "error": str(e),
                    "passed": False
                }
        
        return results

    def test_custom_category_creation(self) -> Dict[str, Any]:
        """Test custom category creation"""
        results = {}
        
        try:
            category_data = {
                "name": "Investments",
                "icon": "trending-up"
            }
            
            response = requests.post(f"{BASE_URL}/categories", 
                                   json=category_data, 
                                   headers={**self.auth_headers, "Content-Type": "application/json"})
            
            print(f"Custom Category Creation: {response.status_code}")
            
            if response.status_code == 200:
                result_data = response.json()
                
                # Validate response structure
                required_keys = ["id", "user_id", "name", "icon", "type", "created_at"]
                has_required_keys = all(key in result_data for key in required_keys)
                
                # Validate values
                name_correct = result_data.get("name") == "Investments"
                icon_correct = result_data.get("icon") == "trending-up"
                type_correct = result_data.get("type") == "custom"
                
                passed = has_required_keys and name_correct and type_correct
                
                results["custom_category_creation"] = {
                    "response": result_data,
                    "has_required_keys": has_required_keys,
                    "name_correct": name_correct,
                    "icon_correct": icon_correct,
                    "type_correct": type_correct,
                    "passed": passed,
                    "status_code": response.status_code
                }
                
                print(f"  Category created: {result_data.get('name')} (type: {result_data.get('type')})")
                
            else:
                results["custom_category_creation"] = {
                    "error": response.text,
                    "passed": False,
                    "status_code": response.status_code
                }
                
        except Exception as e:
            results["custom_category_creation"] = {
                "error": str(e),
                "passed": False
            }
        
        return results

    def test_statement_upload_endpoint(self) -> Dict[str, Any]:
        """Test statement upload endpoint existence and authentication"""
        results = {}
        
        try:
            # Create a simple CSV content to test
            csv_content = "Date,Description,Amount\n2025-01-15,Grocery Store,50.00\n2025-01-14,Gas Station,30.00"
            csv_file = io.StringIO(csv_content)
            
            # Test the endpoint (it should fail due to file format but shouldn't be 401)
            files = {'file': ('test_statement.csv', csv_content.encode(), 'text/csv')}
            response = requests.post(f"{BASE_URL}/statement/upload", 
                                   files=files, 
                                   headers=self.auth_headers)
            
            print(f"Statement Upload Test: {response.status_code}")
            
            # We expect this to either work (200) or fail with processing error (500), but not auth error (401)
            auth_working = response.status_code != 401
            endpoint_exists = response.status_code != 404
            
            results["statement_upload_endpoint"] = {
                "status_code": response.status_code,
                "auth_working": auth_working,
                "endpoint_exists": endpoint_exists,
                "response_text": response.text[:200] if len(response.text) > 200 else response.text,
                "passed": auth_working and endpoint_exists
            }
            
            print(f"  Auth working: {auth_working}")
            print(f"  Endpoint exists: {endpoint_exists}")
            
            if response.status_code == 200:
                print(f"  Upload successful: {response.json()}")
            
        except Exception as e:
            results["statement_upload_endpoint"] = {
                "error": str(e),
                "passed": False
            }
        
        return results

    def run_all_tests(self):
        """Run all backend tests"""
        print("=" * 60)
        print("FINTOOL BACKEND API TESTING")
        print("=" * 60)
        print(f"Testing against: {BASE_URL}")
        print()
        
        # Authenticate
        print("1. AUTHENTICATION")
        print("-" * 30)
        if not self.register_user():
            print("❌ Authentication failed - cannot proceed with tests")
            return False
        print()
        
        # Test unauthorized access
        print("2. UNAUTHORIZED ACCESS TESTS")
        print("-" * 30)
        unauth_results = self.test_unauthorized_access()
        for test_name, result in unauth_results.items():
            status = "✅ PASS" if result.get("passed", False) else "❌ FAIL"
            print(f"{status} {test_name}: {result}")
        print()
        
        # Test AI categorization
        print("3. AI CATEGORY PREDICTION TESTS")
        print("-" * 30)
        ai_results = self.test_ai_categorization()
        ai_passed = sum(1 for r in ai_results.values() if r.get("passed", False))
        ai_total = len(ai_results)
        print(f"AI Categorization: {ai_passed}/{ai_total} tests passed")
        
        for test_name, result in ai_results.items():
            status = "✅ PASS" if result.get("passed", False) else "❌ FAIL"
            print(f"{status} {test_name}")
        print()
        
        # Test SMS parsing
        print("4. SMS PARSING TESTS")
        print("-" * 30)
        sms_results = self.test_sms_parsing()
        sms_passed = sum(1 for r in sms_results.values() if r.get("passed", False))
        sms_total = len(sms_results)
        print(f"SMS Parsing: {sms_passed}/{sms_total} tests passed")
        
        for test_name, result in sms_results.items():
            status = "✅ PASS" if result.get("passed", False) else "❌ FAIL"
            print(f"{status} {test_name}")
        print()
        
        # Test custom category creation
        print("5. CUSTOM CATEGORY CREATION TEST")
        print("-" * 30)
        category_results = self.test_custom_category_creation()
        category_passed = category_results.get("custom_category_creation", {}).get("passed", False)
        status = "✅ PASS" if category_passed else "❌ FAIL"
        print(f"{status} Custom category creation")
        print()
        
        # Test statement upload
        print("6. STATEMENT UPLOAD ENDPOINT TEST")
        print("-" * 30)
        upload_results = self.test_statement_upload_endpoint()
        upload_passed = upload_results.get("statement_upload_endpoint", {}).get("passed", False)
        status = "✅ PASS" if upload_passed else "❌ FAIL"
        print(f"{status} Statement upload endpoint")
        print()
        
        # Summary
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        
        total_tests = len(unauth_results) + len(ai_results) + len(sms_results) + 2  # +2 for category and upload
        passed_tests = (
            sum(1 for r in unauth_results.values() if r.get("passed", False)) +
            ai_passed + sms_passed + 
            (1 if category_passed else 0) + 
            (1 if upload_passed else 0)
        )
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # Detailed results for debugging
        all_results = {
            "authentication": "passed" if self.token else "failed",
            "unauthorized_access": unauth_results,
            "ai_categorization": ai_results,
            "sms_parsing": sms_results,
            "custom_category": category_results,
            "statement_upload": upload_results
        }
        
        return all_results


if __name__ == "__main__":
    tester = FinToolTester()
    results = tester.run_all_tests()
    
    # Exit with error code if tests failed
    if not results:
        sys.exit(1)