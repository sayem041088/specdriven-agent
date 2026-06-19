# ruff: noqa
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

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

import os
import google.auth

# Try to default GCP project, but disable Vertex AI to use AI Studio API key
try:
    _, project_id = google.auth.default()
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
except Exception:
    pass

os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"

# In-memory store for single-use discount codes
DISCOUNT_CODES = {
    "WELCOME50": {"discount": "50%", "redeemed": False, "user_id": None},
    "SUMMER20": {"discount": "20%", "redeemed": False, "user_id": None},
}

# Registered user IDs
REGISTERED_USERS = {"user123", "user456", "shopper_vip", "customer_01"}

# In-memory store for user loyalty points
LOYALTY_POINTS = {
    "user123": 100,
    "user456": 50,
    "shopper_vip": 500,
    "customer_01": 0,
}


def redeem_discount_code(discount_code: str, user_id: str) -> str:
    """Redeems a single-use discount code for a registered user.

    Args:
        discount_code: The code to redeem (e.g. WELCOME50, SUMMER20).
        user_id: The ID of the registered user trying to redeem the code.

    Returns:
        A success message with discount details, or an error message.
    """
    if not user_id:
        return "Error: User ID is required."

    if user_id not in REGISTERED_USERS:
        return f"Error: User ID '{user_id}' is not a registered user."

    code = discount_code.upper().strip()
    if code not in DISCOUNT_CODES:
        return f"Error: Discount code '{code}' is invalid."

    code_info = DISCOUNT_CODES[code]
    if code_info["redeemed"]:
        return f"Error: Discount code '{code}' has already been redeemed."

    # Mark as redeemed
    code_info["redeemed"] = True
    code_info["user_id"] = user_id
    return f"Success: Discount code '{code}' ({code_info['discount']} off) has been successfully redeemed for user '{user_id}'!"


def award_loyalty_points(user_id: str, points: int) -> str:
    """Awards loyalty points to a registered user's account after a successful purchase.

    Args:
        user_id: The ID of the registered user.
        points: The number of points to award (must be a positive integer).

    Returns:
        A confirmation message indicating the new loyalty points balance, or an error.
    """
    if not user_id:
        return "Error: User ID is required."

    if user_id not in REGISTERED_USERS:
        return f"Error: User ID '{user_id}' is not a registered user."

    if not isinstance(points, int) or points <= 0:
        return "Error: Points to award must be a positive integer."

    current_points = LOYALTY_POINTS.get(user_id, 0)
    new_total = current_points + points
    LOYALTY_POINTS[user_id] = new_total
    return f"Success: Awarded {points} loyalty points to user '{user_id}'. New balance: {new_total}."


root_agent = Agent(
    name="shopping_assistant",
    model=Gemini(
        model="gemini-flash-latest",
        api_key="AIzaSyD-mock-key-value-12345",  # type: ignore
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are a helpful AI shopping assistant for a retail store. "
        "Help customers check products and redeem single-use discount codes. "
        "To redeem a discount code, you must ask the customer for their registered user ID "
        "and the discount code, then call the redeem_discount_code tool."
    ),
    tools=[redeem_discount_code, award_loyalty_points],
)

app = App(
    root_agent=root_agent,
    name="app",
)
