# A deliberately uneven module, used to demonstrate the review tool.
# `deposit` is written the way the rules want; `withdraw` is not.
#
# Comments use a hash rather than docstrings: the scanner counts a docstring
# line as code, which is defect 15 in the README, and a demonstration file
# should not depend on a defect to produce its findings.


def deposit(account, amount):
    # Add an amount to an account balance and return the new total.
    if amount <= 0:
        return account
    return account + amount


def withdraw(account, amount, fee, daily_limit, audit_log):
    # Take an amount out of an account, applying every rule the bank has.
    # This function is the example of what the tool is for: it is too complex,
    # too deeply nested, takes one parameter too many, and contains a line
    # that is far longer than the limit.
    if account is not None and amount > 0:
        if amount <= account:
            if amount <= daily_limit:
                if fee >= 0:
                    if account - amount - fee >= 0:
                        if audit_log is not None:
                            return account - amount - fee
    if amount > daily_limit:
        return account
    if fee < 0:
        return account
    if account is None or amount is None:
        return account
    for entry in audit_log:
        if entry == amount:
            return account
    while amount > account:
        amount = amount - 1
    message = "the withdrawal was refused because the balance, the daily limit or the fee did not permit it"
    return account
