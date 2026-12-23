/* BAD ROYALE · Brand new in the Item Shop: Charlie. Facts: sources/. */
window.SCENE = TPL.drop({
 "title": [
  "Brand new",
  "in the Item Shop"
 ],
 "tone": "new",
 "cards": [
  {
   "name": "Charlie",
   "rarity": "epic",
   "img": "../../badroyale/video/auto/2026-12-23-now/img/Character_RepsSlate.png"
  },
  {
   "name": "Smiling Friend",
   "rarity": "rare",
   "img": "../../badroyale/video/auto/2026-12-23-now/img/Backpack_RepsSlate.png"
  }
 ],
 "name": "Charlie",
 "contents": "Charlie and Smiling Friend",
 "price": {
  "final": 1500,
  "regular": 1500
 },
 "when": "In the shop until Jan 1",
 "ask": [
  "Are you",
  "getting it?"
 ],
 "caption": "#EpicPartner Brand new in the Item Shop: Charlie",
 "claims": [
  {
   "text": "Charlie is in the Item Shop for 2026-12-23",
   "source": "shop.json",
   "match": [
    "Charlie",
    "\"date\": \"2026-12-23"
   ]
  },
  {
   "text": "Price 1,500 V-Bucks (listed regular price 1,500)",
   "source": "shop.json",
   "match": [
    "\"regularPrice\": 1500, \"finalPrice\": 1500"
   ]
  },
  {
   "text": "Listing started 2026-12-23",
   "source": "shop.json",
   "match": [
    "2026-12-23T00:00:00Z"
   ]
  },
  {
   "text": "Charlie is part of the listing",
   "source": "shop.json",
   "match": [
    "Charlie"
   ]
  },
  {
   "text": "Smiling Friend is part of the listing",
   "source": "shop.json",
   "match": [
    "Smiling Friend"
   ]
  },
  {
   "text": "Brand new: first added to the game in the last 14 days",
   "source": "shop.json",
   "match": [
    "\"added\": \"2026-12-22T17:00:38Z\""
   ]
  }
 ]
});
