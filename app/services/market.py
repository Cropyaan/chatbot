from app.utils.logger import get_logger

log = get_logger("market")

MOCK_PRICES = {
    "rice": {"price": "₹2,150/quintal", "mandi": "Guntur", "trend": "stable"},
    "wheat": {"price": "₹2,275/quintal", "mandi": "Karnal", "trend": "rising"},
    "cotton": {"price": "₹6,800/quintal", "mandi": "Adilabad", "trend": "falling"},
    "tomato": {"price": "₹1,200/quintal", "mandi": "Madanapalle", "trend": "rising"},
    "onion": {"price": "₹1,800/quintal", "mandi": "Nashik", "trend": "stable"},
    "chilli": {"price": "₹14,500/quintal", "mandi": "Guntur", "trend": "rising"},
    "groundnut": {"price": "₹5,600/quintal", "mandi": "Anantapur", "trend": "stable"},
    "maize": {"price": "₹1,950/quintal", "mandi": "Nizamabad", "trend": "falling"},
    "sugarcane": {"price": "₹3,100/quintal", "mandi": "Kolhapur", "trend": "stable"},
    "turmeric": {"price": "₹12,800/quintal", "mandi": "Erode", "trend": "rising"},
}


def get_market_price(crop: str) -> str:
    """Mock mandi price API. Replace with data.gov.in / Agmarknet in production."""
    crop_lower = crop.lower().strip()
    log.info("Fetching market price for: %s", crop_lower)

    if crop_lower in MOCK_PRICES:
        info = MOCK_PRICES[crop_lower]
        return (
            f"Market price for {crop.capitalize()}: {info['price']} "
            f"at {info['mandi']} mandi. Trend: {info['trend']}. "
            f"Last updated: today."
        )
    return (
        f"Market price data for '{crop}' is not available at the moment. "
        f"Please check with your local mandi or visit agmarknet.gov.in."
    )


def extract_crop(query: str) -> str:
    """Extract crop name from query."""
    words = query.lower().split()
    for crop in MOCK_PRICES:
        if crop in words:
            return crop
    price_keywords = {"price", "rate", "cost", "mandi", "market"}
    filtered = [w.strip("?.,!") for w in words if w.strip("?.,!") not in price_keywords and len(w) > 2]
    if filtered:
        return filtered[-1]
    return "crop"
