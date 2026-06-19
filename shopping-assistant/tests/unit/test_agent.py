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

from app.agent import (
    DISCOUNT_CODES,
    LOYALTY_POINTS,
    award_loyalty_points,
    redeem_discount_code,
)


def test_redeem_discount_code_success() -> None:
    # Reset state
    DISCOUNT_CODES["WELCOME50"]["redeemed"] = False
    DISCOUNT_CODES["WELCOME50"]["user_id"] = None

    res = redeem_discount_code("WELCOME50", "user123")
    assert "Success" in res
    assert DISCOUNT_CODES["WELCOME50"]["redeemed"] is True
    assert DISCOUNT_CODES["WELCOME50"]["user_id"] == "user123"


def test_redeem_discount_code_unregistered_user() -> None:
    res = redeem_discount_code("WELCOME50", "unregistered_guy")
    assert "Error: User ID 'unregistered_guy' is not a registered user." in res


def test_redeem_discount_code_invalid_code() -> None:
    res = redeem_discount_code("INVALID_CODE", "user123")
    assert "Error: Discount code 'INVALID_CODE' is invalid." in res


def test_redeem_discount_code_already_redeemed() -> None:
    # Reset and redeem once
    DISCOUNT_CODES["SUMMER20"]["redeemed"] = False
    DISCOUNT_CODES["SUMMER20"]["user_id"] = None

    res1 = redeem_discount_code("SUMMER20", "user123")
    assert "Success" in res1

    # Try redeeming again
    res2 = redeem_discount_code("SUMMER20", "user456")
    assert "Error: Discount code 'SUMMER20' has already been redeemed." in res2


def test_award_loyalty_points_success() -> None:
    # Reset state
    LOYALTY_POINTS["user123"] = 100

    res = award_loyalty_points("user123", 50)
    assert "Success" in res
    assert LOYALTY_POINTS["user123"] == 150


def test_award_loyalty_points_unregistered_user() -> None:
    res = award_loyalty_points("unregistered_guy", 50)
    assert "Error: User ID 'unregistered_guy' is not a registered user." in res


def test_award_loyalty_points_invalid_points() -> None:
    # Test zero points
    res1 = award_loyalty_points("user123", 0)
    assert "Error: Points to award must be a positive integer." in res1

    # Test negative points
    res2 = award_loyalty_points("user123", -10)
    assert "Error: Points to award must be a positive integer." in res2

    # Test non-integer points (e.g. float)
    res3 = award_loyalty_points("user123", 10.5)
    assert "Error: Points to award must be a positive integer." in res3
