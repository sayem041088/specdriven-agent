# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from app.agent import DISCOUNT_CODES, redeem_discount_code


def test_security_empty_user_id() -> None:
    # Guardrail: User ID is required
    res = redeem_discount_code("WELCOME50", "")
    assert "Error: User ID is required." in res


def test_security_unregistered_user_id() -> None:
    # Guardrail: User ID must be in REGISTERED_USERS
    res = redeem_discount_code("WELCOME50", "malicious_user")
    assert "Error: User ID 'malicious_user' is not a registered user." in res


def test_security_invalid_discount_code() -> None:
    # Guardrail: Code must be a valid option (WELCOME50, SUMMER20)
    res = redeem_discount_code("EXPIRED99", "user123")
    assert "Error: Discount code 'EXPIRED99' is invalid." in res


def test_security_double_redemption_blocked() -> None:
    # Guardrail: Single-use discount codes can only be redeemed once
    # Reset state
    DISCOUNT_CODES["WELCOME50"]["redeemed"] = False
    DISCOUNT_CODES["WELCOME50"]["user_id"] = None

    # First redemption succeeds
    res1 = redeem_discount_code("WELCOME50", "user123")
    assert "Success" in res1

    # Second redemption fails
    res2 = redeem_discount_code("WELCOME50", "user456")
    assert "Error: Discount code 'WELCOME50' has already been redeemed." in res2


def test_security_normalization_resilience() -> None:
    # Guardrail: Code normalization (whitespace stripping and case-insensitivity)
    # Reset state
    DISCOUNT_CODES["SUMMER20"]["redeemed"] = False
    DISCOUNT_CODES["SUMMER20"]["user_id"] = None

    # Mixed-case and padded whitespace input
    res = redeem_discount_code("  summer20  ", "user123")
    assert "Success" in res
    assert DISCOUNT_CODES["SUMMER20"]["redeemed"] is True
    assert DISCOUNT_CODES["SUMMER20"]["user_id"] == "user123"
