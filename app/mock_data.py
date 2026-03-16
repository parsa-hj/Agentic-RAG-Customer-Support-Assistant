from typing import Dict

# Centralized mock dataset for realistic order and shipping records.
MOCK_ORDER_DB: Dict[str, Dict[str, str]] = {
    "123": {
        
        "item_summary": "2x Wireless Earbuds",
        "status": "in transit",
        "location": "Kansas City, MO",
        "eta": "tomorrow by 8 PM",
        "shipping_updates": "no delays due to weather",
        "carrier": "UPS",
        "last_update": "2026-03-15 09:14 AM",
        "total": "$89.98",
    },
    "456": {
        
        "item_summary": "1x Espresso Machine",
        "status": "processing",
        "location": "Denver Fulfillment Center",
        "eta": "in 2 days",
        "shipping_updates": "carrier pickup scheduled for tonight",
        "carrier": "FedEx",
        "last_update": "2026-03-15 07:42 AM",
        "total": "$249.00",
    },
    "789": {
        
        "item_summary": "3x Organic Cotton T-Shirts",
        "status": "out for delivery",
        "location": "Brooklyn, NY",
        "eta": "today by 6 PM",
        "shipping_updates": "driver is on route",
        "carrier": "USPS",
        "last_update": "2026-03-15 11:02 AM",
        "total": "$72.00",
    },
    "901": {
        
        "item_summary": "1x Standing Desk",
        "status": "delayed",
        "location": "Memphis, TN",
        "eta": "in 3 days",
        "shipping_updates": "minor delay due to carrier volume",
        "carrier": "DHL",
        "last_update": "2026-03-14 06:28 PM",
        "total": "$399.99",
    },
    "234": {
        
        "item_summary": "1x Blender, 1x To-Go Cup Set",
        "status": "label created",
        "location": "Phoenix, AZ",
        "eta": "in 4 days",
        "shipping_updates": "shipment information sent to carrier",
        "carrier": "UPS",
        "last_update": "2026-03-15 08:03 AM",
        "total": "$118.50",
    },
    "567": {
        
        "item_summary": "4x LED Smart Bulbs",
        "status": "delivered",
        "location": "Austin, TX",
        "eta": "delivered yesterday",
        "shipping_updates": "package delivered at front door",
        "carrier": "FedEx",
        "last_update": "2026-03-14 01:56 PM",
        "total": "$64.00",
    },
}