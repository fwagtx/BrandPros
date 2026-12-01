/* BAD ROYALE · Just dropped in the Item Shop: Jellie Bundle. Facts: sources/. */
window.SCENE = TPL.drop({
 "title": [
  "Just dropped",
  "in the Item Shop"
 ],
 "tone": "new",
 "cards": [
  {
   "name": "Jellie",
   "rarity": "rare",
   "img": "../../badroyale/video/auto/2026-12-01-now/img/CID_664_Athena_Commando_M_Gummi.png"
  },
  {
   "name": "Shellie",
   "rarity": "rare",
   "img": "../../badroyale/video/auto/2026-12-01-now/img/BID_454_Gummi.png"
  },
  {
   "name": "Scampi",
   "rarity": "rare",
   "img": "../../badroyale/video/auto/2026-12-01-now/img/Pickaxe_ID_342_GummiMale1H.png"
  }
 ],
 "name": "Jellie Bundle",
 "contents": "Jellie, Shellie, Scampi and 2 more items",
 "price": {
  "final": 2000,
  "regular": 3700
 },
 "when": "In the shop until Dec 2",
 "ask": [
  "Are you",
  "getting it?"
 ],
 "caption": "#EpicPartner Just dropped in the Item Shop: Jellie Bundle",
 "claims": [
  {
   "text": "Jellie Bundle is in the Item Shop for 2026-12-01",
   "source": "shop.json",
   "match": [
    "Jellie Bundle",
    "\"date\": \"2026-12-01"
   ]
  },
  {
   "text": "Price 2,000 V-Bucks (listed regular price 3,700)",
   "source": "shop.json",
   "match": [
    "\"regularPrice\": 3700, \"finalPrice\": 2000"
   ]
  },
  {
   "text": "Listing started 2026-12-01",
   "source": "shop.json",
   "match": [
    "2026-12-01T00:00:00Z"
   ]
  },
  {
   "text": "Jellie is part of the listing",
   "source": "shop.json",
   "match": [
    "Jellie"
   ]
  },
  {
   "text": "Shellie is part of the listing",
   "source": "shop.json",
   "match": [
    "Shellie"
   ]
  },
  {
   "text": "Scampi is part of the listing",
   "source": "shop.json",
   "match": [
    "Scampi"
   ]
  },
  {
   "text": "Man O' War is part of the listing",
   "source": "shop.json",
   "match": [
    "Man O' War"
   ]
  }
 ]
});
