import google.generativeai as genai

# Your Key
API_KEY = 'AIzaSyBB6Pnwwa_oI0RpnBUyD5diF359l-cAr44'
genai.configure(api_key=API_KEY)

print("--- Checking available models ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            # We only want to see models that generate text
            print(f"Model Name: {m.name}")
except Exception as e:
    print(f"Error: {e}")