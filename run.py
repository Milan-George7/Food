from Foodimg2Ing import app

# FORCE routes to load into THIS app
import Foodimg2Ing.routes

print("Registered routes:")
print(app.url_map)

if __name__ == "__main__":
    # CRITICAL: disable Windows reloader
    app.run(debug=False, use_reloader=False)
    app.run(host="0.0.0.0", port=5000)

