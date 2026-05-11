import json
import urllib.request
import urllib.error
from datetime import datetime

from services.firebase_config import FIREBASE_PROJECT_ID
from services.user_config import get_user_id, get_id_token


def firestore_value(value):
    if isinstance(value, int):
        return {"integerValue": value}

    if isinstance(value, float):
        return {"doubleValue": value}

    return {"stringValue": str(value)}


def build_trade_doc(trade):
    return {
        "fields": {
            "date": firestore_value(trade.get("date", "")),
            "ticker": firestore_value(trade.get("ticker", "")),
            "entry_price": firestore_value(trade.get("entry_price", "")),
            "cash_per_trade": firestore_value(trade.get("cash_per_trade", "")),
            "bucket": firestore_value(trade.get("bucket", "")),
            "saved_at": firestore_value(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        }
    }


def save_trades_to_history(trades):
    user_id = get_user_id()
    id_token = get_id_token()

    if not user_id or not id_token:
        return False, "User is not logged in"

    if not trades:
        return False, "No saved trades selected"

    url = (
        f"https://firestore.googleapis.com/v1/projects/{FIREBASE_PROJECT_ID}"
        f"/databases/(default)/documents/users/{user_id}/trade_history"
    )

    try:
        for trade in trades:
            data = json.dumps(build_trade_doc(trade)).encode("utf-8")

            request = urllib.request.Request(
                url,
                data=data,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {id_token}"
                },
                method="POST"
            )

            urllib.request.urlopen(request)

        return True, "Trades saved successfully"

    except urllib.error.HTTPError as error:
        return False, error.read().decode("utf-8")

    except Exception as error:
        return False, f"Failed to save trades: {error}"

def normal_value(value):
    if "stringValue" in value:
        return value["stringValue"]

    if "integerValue" in value:
        return int(value["integerValue"])

    if "doubleValue" in value:
        return float(value["doubleValue"])

    return ""

# convert firestore document into normal trade dict
def firestore_doc_to_trade(doc):
    fields = doc.get("fields", {})
    trade = {}

    for key, value in fields.items():
        trade[key] = normal_value(value)

    return trade


def get_saved_trades():
    user_id = get_user_id()
    id_token = get_id_token()

    if not user_id or not id_token:
        return None, "User is not logged in"

    url = (
        f"https://firestore.googleapis.com/v1/projects/{FIREBASE_PROJECT_ID}"
        f"/databases/(default)/documents/users/{user_id}/trade_history"
    )

    try:
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {id_token}"
            },
            method="GET"
        )

        response = urllib.request.urlopen(request)
        data = json.loads(response.read().decode("utf-8"))

        all_trades = []

        for doc in data.get("documents", []):
            trade = firestore_doc_to_trade(doc)
            all_trades.append(trade)

        return all_trades, "Trade history loaded successfully"

    except urllib.error.HTTPError as error:
        return None, error.read().decode("utf-8")

    except Exception as error:
        return None, f"Failed to load trades: {error}"