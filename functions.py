
from geopy.distance import geodesic
from dotenv import load_dotenv
import os
import requests

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

#Zipcode coordinates
def zipcode_coordinates(zipcode):
    url = "https://maps.googleapis.com/maps/api/geocode/json" 
    params = {"address": zipcode, "key": GOOGLE_API_KEY}
    response = requests.get(url, params=params)
    data = response.json()

    if data["status"] != "OK":
        return None
    location = data["results"][0]["geometry"]["location"]
    return location["lat"], location["lng"]


def calculate_distance(lat1, lng1, lat2, lng2):
    user_location = (lat1, lng1)
    restaurant_location = (lat2, lng2)
    distance = geodesic(user_location, restaurant_location).miles

    return round(distance, 1)

def create_explanation(mood, restaurant_name, food_type, rating, distance):
    if mood == "Healthy":
        if distance <= 2:
           return f"{restaurant_name} is a healthy option very close to your location."
        elif rating >= 4.7:
            return f"{restaurant_name} stands out for its excellent {rating} rating and healthy dining options."
        else:
            return f"{restaurant_name} offers healthy choices and is worth considering for a balanced meal."
    if mood == "Quick Bite":
        if distance <= 2:
            return f"{restaurant_name} is one of the closest options for a quick meal."
        elif food_type.lower() == "meal takeaway":
            return f"{restaurant_name} specializes in takeout, making it convenient for a quick bite."
        else:
            return f"{restaurant_name} offers a fast and convenient dining option nearby."
    if mood == "Celebrating":
        if rating >= 4.5:
            return f"{restaurant_name} is highly rated and could be a great place for a special occasion."
        elif "fine dining" in food_type.lower():
            return f"{restaurant_name} offers a fine dining experience suitable for celebrations."
        else:
            return f"{restaurant_name} provides a memorable dining experience for a celebration."
    if mood == "Tired":
        if distance <= 2:
            return f"{restaurant_name} is very close by, making it an easy comfort-food choice."
        elif rating >= 4.5:
            return f"{restaurant_name} combines strong reviews with comfort-food options."
        else:
            return f"{restaurant_name} is a nearby option when you're looking for something comforting."

#Restaurants near coordinates
def search_restaurants(zipcode, mood):
    coordinates = zipcode_coordinates(zipcode)
    latitude = coordinates[0]
    longitude = coordinates[1]

    if coordinates is None:
        return[]
    mood_categories = {"Tired": {
                            "keyword": "comfort food", "radius":3000},
                       "Quick Bite": {
                           "keyword": "quick lunch takeout restaurants", "radius":4000},
                       "Celebrating": {
                           "keyword": "fine dining", "radius": 8000},
                       "Healthy":{
                           "keyword": "healthy food", "radius": 5000}}
    
    
    keyword = mood_categories[mood]["keyword"]
    radius = mood_categories[mood]["radius"]

    url = "https://places.googleapis.com/v1/places:searchText"
    headers = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": GOOGLE_API_KEY,
    "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.rating,places.types,places.location,places.googleMapsUri,places.photos"
    }
    body = {
    "textQuery": f"{keyword} near {zipcode}" + " restaurant", "maxResultCount": 5, "locationBias": {"circle": {
    "center": {
        "latitude": latitude,
        "longitude": longitude
        },
    "radius": radius
        }
      }
    }
    response = requests.post(url, headers=headers, json=body)
    data = response.json()

    restaurants = []

    for place in data.get("places", []):
    #  print(place["types"])
    #  print(place["location"]) for testing
     restaurant_name = place["displayName"]["text"]
     rating = place.get("rating", 0)
     if rating < 3.8:
            continue
     food_type = place["types"][0].replace("_", " ").title()
     distance = calculate_distance(latitude, longitude, place["location"]["latitude"], place["location"]["longitude"])
     explanation = create_explanation(mood, restaurant_name, food_type, rating, distance)
     google_link = place.get("googleMapsUri", "")
     photo_url = ""

     photo_url = ""

     if "photos" in place:
         photo_name = place["photos"][0]["name"]
         photo_url = f"https://places.googleapis.com/v1/{photo_name}/media?maxWidthPx=600&maxHeightPx=400&key={GOOGLE_API_KEY}"

     restaurants.append({
        "name": restaurant_name,
        "address": place["formattedAddress"],
        "rating": rating,
        "food_type": food_type,
        "explanation" : explanation,
        "distance": distance,
        "google_link": google_link,
        "photo_url": photo_url
     }
   
     )
    restaurants.sort(
    key=lambda r: (-r["rating"], r["distance"])
        )
    return restaurants

# test
if __name__ == "__main__":
    print(zipcode_coordinates("98012"))
    print(search_restaurants("98012", "Healthy"))
    print(search_restaurants("98012", "Celebrating"))
    print(search_restaurants("98012", "Quick Bite"))
    print(search_restaurants("98012", "Tired"))

   