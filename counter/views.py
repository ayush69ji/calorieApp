from django.shortcuts import render
import requests

def home(request):
    if request.method == 'POST':
        query = request.POST['query']
        api_key = 'f9AEDmOFA298oFUgINF2YyWYd1LGvEHLf4sgqmlA'
        search_url = f'https://api.nal.usda.gov/fdc/v1/foods/search?api_key={api_key}&query={query}'

        try:
            search_response = requests.get(search_url)
            if search_response.status_code != 200:
                raise Exception("Search request failed")

            search_data = search_response.json()

            if 'foods' not in search_data or not search_data['foods']:
                return render(request, 'home.html', {
                    'api': "No data found for this item. Try something else."
                })

            food = search_data['foods'][0]
            nutrients = {n['nutrientName']: n for n in food.get('foodNutrients', [])}

            # Build structured response
            api_data = {
                'name': food.get('description', 'Unknown'),
                'calories': round(nutrients.get('Energy', {}).get('value', 0)),
                'carbohydrates_total_g': round(nutrients.get('Carbohydrate, by difference', {}).get('value', 0), 2),
                'cholesterol_mg': round(nutrients.get('Cholesterol', {}).get('value', 0), 2),
                'fat_total_g': round(nutrients.get('Total lipid (fat)', {}).get('value', 0), 2),
                'fiber_g': round(nutrients.get('Fiber, total dietary', {}).get('value', 0), 2),
                'potassium_mg': round(nutrients.get('Potassium, K', {}).get('value', 0), 2),
                'protein_g': round(nutrients.get('Protein', {}).get('value', 0), 2),
                'sodium_mg': round(nutrients.get('Sodium, Na', {}).get('value', 0), 2),
                'sugar_g': round(nutrients.get('Sugars, total including NLEA', {}).get('value', 0), 2),
            }

            # Calculate exercise time (rough estimates)
            cal = api_data['calories']
            api_data['jog_minutes'] = round((cal / 378) * 60) if cal > 0 else 0
            api_data['yoga_minutes'] = round((cal / 223) * 60) if cal > 0 else 0
            api_data['gym_minutes'] = round((cal / 483) * 60) if cal > 0 else 0
            api_data['walk_minutes'] = round((cal / 294) * 60) if cal > 0 else 0

            return render(request, 'home.html', {'api': api_data})

        except Exception as e:
            print("ERROR:", e)
            return render(request, 'home.html', {
                'api': "Failed to fetch data. Please try again later."
            })

    return render(request, 'home.html')
