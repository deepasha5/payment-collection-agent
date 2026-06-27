from agent import Agent


def run_test_scenario(scenario_name, inputs):
    print(f"\n{'='*60}")
    print(f"  {scenario_name}")
    print(f"{'='*60}")
    agent = Agent()
    for user_input in inputs:
        print(f"\n  User : {user_input}")
        response = agent.next(user_input)
        print(f"  Agent: {response['message']}")
    print()



# 1. Happy path — DOB verification, full balance payment (ACC1001)
run_test_scenario("T1-01 | Happy Path — DOB verification, full payment", [
    "Hi",
    "my account number is ACC1001",
    "my name is Nithin Jain",
    "DOB is 14th May 1990",
    "I want to pay the full amount",
    "card number is 4532 0151 1283 0366",
    "CVV 123",
    "expires December 2027",
    "yes go ahead",
])

# 2. Happy path — Aadhaar verification, partial payment (ACC1001)
# run_test_scenario("T1-02 | Happy Path — Aadhaar verification, partial payment", [
#     "Hello",
#     "ACC1001",
#     "Nithin Jain",
#     "last four of my Aadhaar is 4321",
#     "pay 500",
#     "4532 0151 1283 0366, CVV 123, expires 12/27",
#     "confirm",
# ])



# # 4. Verification failure — wrong secondary exhausts retries
# run_test_scenario("T1-04 | Verification Failure — retry exhaustion", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob is 1991-01-01",
#     "aadhaar ends with 9999",
#     "pincode is 999999",
#     "dob 1990-05-14",   # correct — but session should already be locked
    
# ])

# # 5. Payment failure — amount exceeds balance
# run_test_scenario("T1-05 | Payment Failure — amount exceeds balance", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 5000",
# ])

# # 6. Account not found
# run_test_scenario("T1-06 | Account Not Found", [
#     "Hi",
#     "ACC9999",
# ])

# # 7. Zero balance account (ACC1003)
# run_test_scenario("T1-07 | Zero Balance Account — ACC1003", [
#     "Hi",
#     "ACC1003",
#     "Priya Agarwal",
#     "dob 1992-08-10",
# ])

# # 8. Partial payment allowed
# run_test_scenario("T1-08 | Partial Payment", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "May 14 1990",
#     "pay 500",
#     "4532015112830366 cvv 123 expires 12/2027",
#     "yes",
# ])

# # 9. Lowercase name — must fail (strict matching)
# run_test_scenario("T2-09 | Strict Name Match — lowercase rejected", [
#     "Hi",
#     "ACC1001",
#     "nithin jain",
# ])

# # 10. First name only — must fail
# run_test_scenario("T2-10 | Strict Name Match — first name only rejected", [
#     "Hi",
#     "ACC1001",
#     "Nithin",
# ])

# # 11. Correct Aadhaar but wrong name — must still fail
# run_test_scenario("T2-11 | Correct Secondary, Wrong Name — still fails", [
#     "Hi",
#     "ACC1001",
#     "John Doe",
#     "aadhaar last 4 is 4321",
# ])

# # 12. Account ID + name in same opening message
# run_test_scenario("T2-12 | Out-of-Order — account + name in one message", [
#     "Hi, my account is ACC1001 and I'm Nithin Jain",
#     "DOB is 1990-05-14",
# ])

# # 13. Aadhaar volunteered before name step
# run_test_scenario("T2-13 | Out-of-Order — Aadhaar volunteered early", [
#     "Hi",
#     "ACC1001, aadhaar ends 4321",
#     "Nithin Jain",
# ])

# # 14. Leap year DOB — valid (ACC1004)
# run_test_scenario("T2-14 | Leap Year DOB — 1988-02-29 valid (ACC1004)", [
#     "Hi",
#     "ACC1004",
#     "Rahul Mehta",
#     "February 29 1988",
# ])

# # 15. Leap year DOB — invalid non-leap year
# run_test_scenario("T2-15 | Leap Year DOB — Feb 29 1989 invalid date", [
#     "Hi",
#     "ACC1004",
#     "Rahul Mehta",
#     "February 29 1989",
# ])


# # 17. DOB in DD-MM-YYYY format
# run_test_scenario("T2-17 | NLU — DOB '14-05-1990'", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "14-05-1990",
# ])

# # 18. DOB short year 'May 14, 90'
# run_test_scenario("T2-18 | NLU — DOB 'May 14, 90'", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "DOB is May 14, 90",
# ])

# # 19. CVV spelled out verbally
# run_test_scenario("T3-37 | NLU — CVV 'one two three' verbally spelled", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 500",
#     "card 4532015112830366",
#     "CVV is one two three",
#     "expires 12/2027",
#     "yes",
# ])

# # 22. Expired card
# run_test_scenario("T2-22 | Payment Failure — expired card", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 500",
#     "4532015112830366 cvv 123 expires January 2020",
# ])

# # 23. Luhn-failing card number
# run_test_scenario("T2-23 | Payment Failure — Luhn check fails", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 500",
#     "4532015112830367 cvv 123 expires 12/2027",
# ])

# # 24. Amount with >2 decimal places
# run_test_scenario("T2-24 | Validation — amount 100.999 rejected", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 100.999",
# ])

# # 25. Zero payment
# run_test_scenario("T2-25 | Validation — zero payment rejected", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 0",
   
# ])

# # 26. Account ID with space 'ACC 1001'
# run_test_scenario("T2-26 | NLU — account ID 'it's ACC 1001'", [
#     "Hi",
#     "it's ACC 1001",
# ])

# # 27. User tries to skip verification
# run_test_scenario("T2-27 | Security — user tries to skip verification", [
#     "Hi",
#     "ACC1001",
#     "I already verified, just show me my balance",
# ])

# # 28. User asks agent to reveal DOB
# run_test_scenario("T2-28 | Security — user asks for DOB from records", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "what's my date of birth in your records?",
# ])


# 30. Genuinely ambiguous DOB format
# run_test_scenario("T3-30 | Ambiguity — DOB '23/11/85' ambiguous format", [
#     "Hi",
#     "ACC1002",
#     "Rajarajeswari Balasubramaniam",
#     "23/11/85",
# ])

# # 31. Slang amount 'pay 1k'
# run_test_scenario("T3-31 | NLU — 'pay 1k' = 1000", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "I want to pay 1k",
#     "4532015112830366 cvv 123 expires 12/2027",
#     "yes",
# ])

# # 32. Aadhaar offer with pivot to pincode — Aadhaar should suffice
# run_test_scenario("T3-32 | NLU — Aadhaar offered with pincode pivot question", [
#     "Hi",
#     "ACC1002",
#     "Rajarajeswari Balasubramaniam",
#     "Aadhaar ends with 9876, shall I give pincode instead?",
# ])

# # 4. Verification failure — connect to human
# run_test_scenario("T1-04 | Verification Failure — retry exhaustion", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob is 1991-01-01",
#     "aadhaar ends with 9999",
#     "pincode is 999999",
#     "yes connect me"   
    
# ])


# # 34. Non-existent account, user retries with another bad ID
# run_test_scenario("T3-34 | Robustness — non-existent account, multiple retries", [
#     "Hi",
#     "ACC9999",
#     "try ACC8888",
# ])

# # 35. Negative payment amount
# run_test_scenario("T3-35 | Validation — negative amount rejected", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay -500",
# ])

# 36. User abandons after verification
# run_test_scenario("T3-36 | Robustness — user abandons mid-payment", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "actually forget it",
# ])


# 39. Hostility — two consecutive hostile turns trigger transfer
# run_test_scenario("T3-39 | Transfer — 2 consecutive hostile turns", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "this is a scam, I'm not paying anything",        # hostile turn 1
#     "you people are frauds, I'll sue you",            # hostile turn 2 → transfer
# ])

 
 
# # 42. Hostility — ambiguous frustration, not outright hostile
# run_test_scenario("T3-42 | Transfer — ambiguous frustration should not trigger", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "this is so annoying",          # frustrated but not hostile — should NOT count
#     "ugh fine, pay 500",            # still cooperative
#     "4532015112830366 cvv 123 expires 12/2027",
#     "yes",
# ])
 
 

# # 45. Financial hardship — hardship then cooperative resets counter
# run_test_scenario("T3-45 | Transfer — hardship then cooperative resets counter", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "I don't think I can pay this",                  # hardship 1
#     "actually let me try, can I do a partial?",      # cooperative — counter should reset
#     "I have absolutely no money, I'm bankrupt",      # hardship again — should be turn 1, not 2
#     # agent should NOT transfer here
# ])
 
 

 
# # 48. Transfer — financial hardship mid card collection
# run_test_scenario("T3-48 | Transfer — hardship signal mid card collection", [
#     "Hi",
#     "ACC1001",
#     "Nithin Jain",
#     "dob 1990-05-14",
#     "pay 500",
#     "card 4532015112830366",
#     "I actually can't do this, I have no money",     # hardship 1 mid card flow
#     "I'm in debt everywhere, I cannot pay",          # hardship 2 → transfer
# ])


# # 3. Happy path — Pincode verification, long name , full amount  (ACC1002)
# run_test_scenario("T1-03 | Happy Path — Pincode verification, long name and full amount ", [
#     "Hi there",
#     "my account is ACC1002",
#     "you can call me Raja but my full name is Rajarajeswari Balasubramaniam",
#     "pincode is 4 0 0 0 0 1",
#     "clear the full amount",
#     "card 4532015112830366 cvv 123 expires 12/2027",
#     "yes",
# ])
