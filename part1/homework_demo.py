import requests

BASE_URL = "http://127.0.0.1:8000/users"

print("=" * 55)
print("Part 1 - Kafka User Management Demo")
print("=" * 55)

# Step 1: CREATE_USER
print("\n[STEP 1] CREATE_USER")
create_payload = {
    "operation": "CREATE_USER",
    "name": "Alice Smith",
    "email": "alice@example.com",
    "age": 28
}
print(f"Sending: {create_payload}")

response = requests.post(BASE_URL, json=create_payload)
create_result = response.json()
print(f"Response: {create_result}")

user_id = create_result.get("userId")
assert create_result.get("success") is True, "CREATE_USER failed!"
print(f"User created with ID: {user_id}")

# Step 2: GET_USER
print("\n[STEP 2] GET_USER")
get_payload = {
    "operation": "GET_USER",
    "userId": user_id
}
print(f"Sending: {get_payload}")

response = requests.post(BASE_URL, json=get_payload)
get_result = response.json()
print(f"Response: {get_result}")

assert get_result.get("success") is True, "GET_USER failed!"
print(f"Retrieved user: {get_result['user']}")

print("\n[DONE] Demo complete. All operations succeeded.")
