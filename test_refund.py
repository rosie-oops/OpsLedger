from refund_engine import execute_refund

print("First refund:")
print(execute_refund(1010, True, "refund-1010"))

print("Duplicate refund:")
print(execute_refund(1010, True, "refund-1010"))

print("Without approval:")
print(execute_refund(1020, False, "refund-1020"))