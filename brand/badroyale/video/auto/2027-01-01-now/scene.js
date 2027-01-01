/* BAD ROYALE · Just dropped in the Item Shop: Mountain Monk Bundle. Facts: sources/. */
window.SCENE = TPL.drop({
 "title": [
  "Just dropped",
  "in the Item Shop"
 ],
 "tone": "new",
 "cards": [
  {
   "name": "Kozaru",
   "rarity": "epic",
   "img": "../../badroyale/video/auto/2027-01-01-now/img/Character_SteelyKendama.png"
  },
  {
   "name": "Ceremonial Gong",
   "rarity": "rare",
   "img": "../../badroyale/video/auto/2027-01-01-now/img/Backpack_SteelyKendama.png"
  },
  {
   "name": "Mythical Maulers",
   "rarity": "rare",
   "img": "../../badroyale/video/auto/2027-01-01-now/img/Pickaxe_SteelyKendama.png"
  }
 ],
 "name": "Mountain Monk Bundle",
 "contents": "Kozaru, Ceremonial Gong, Mythical Maulers and Old World",
 "price": {
  "final": 1600,
  "regular": 2500
 },
 "when": "In the shop until Jan 2",
 "ask": [
  "Are you",
  "getting it?"
 ],
 "caption": "#EpicPartner Just dropped in the Item Shop: Mountain Monk Bundle",
 "claims": [
  {
   "text": "Mountain Monk Bundle is in the Item Shop for 2027-01-01",
   "source": "shop.json",
   "match": [
    "Mountain Monk Bundle",
    "\"date\": \"2027-01-01"
   ]
  },
  {
   "text": "Price 1,600 V-Bucks (listed regular price 2,500)",
   "source": "shop.json",
   "match": [
    "\"regularPrice\": 2500, \"finalPrice\": 1600"
   ]
  },
  {
   "text": "Listing started 2027-01-01",
   "source": "shop.json",
   "match": [
    "2027-01-01T00:00:00Z"
   ]
  },
  {
   "text": "Kozaru is part of the listing",
   "source": "shop.json",
   "match": [
    "Kozaru"
   ]
  },
  {
   "text": "Ceremonial Gong is part of the listing",
   "source": "shop.json",
   "match": [
    "Ceremonial Gong"
   ]
  },
  {
   "text": "Mythical Maulers is part of the listing",
   "source": "shop.json",
   "match": [
    "Mythical Maulers"
   ]
  },
  {
   "text": "Old World is part of the listing",
   "source": "shop.json",
   "match": [
    "Old World"
   ]
  }
 ]
});
