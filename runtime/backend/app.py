import uuid
from flask import Flask, request, jsonify
from datetime import datetime
import os # For environment variable check, if needed for config, but not strictly used here.

# Initialize the Flask application
app = Flask(__name__)

# --- In-memory Data Stores ---
# These are simple Python lists and dictionaries for demonstration.
# In a production environment, this would be replaced by a database (e.g., PostgreSQL, MongoDB).

products_db = [
    {"id": "shoe1", "name": "Classic Leather Sneaker", "brand": "BrandX", "price": 89.99, "image_url": "/images/shoe1.jpg", "description": "Timeless classic for everyday wear.", "sizes_available": [6, 7, 8, 9, 10, 11]},
    {"id": "shoe2", "name": "Running Performance Pro", "brand": "Speedster", "price": 129.99, "image_url": "/images/shoe2.jpg", "description": "Optimized for speed and comfort.", "sizes_available": [7, 8, 9, 10, 11, 12]},
    {"id": "shoe3", "name": "Casual Canvas Loafer", "brand": "ComfortStep", "price": 59.99, "image_url": "/images/shoe3.jpg", "description": "Lightweight and breathable for casual outings.", "sizes_available": [6, 7, 8, 9, 10]},
    {"id": "shoe4", "name": "Hiking Trail Boot", "brand": "TerraFirm", "price": 149.99, "image_url": "/images/shoe4.jpg", "description": "Durable and waterproof for rugged trails.", "sizes_available": [8, 9, 10, 11, 12]},
    {"id": "shoe5", "name": "Elegant High Heels", "brand": "GlamourFeet", "price": 99.99, "image_url": "/images/shoe5.jpg", "description": "Perfect for evening events, stylish and comfortable.", "sizes_available": [5, 6, 7, 8, 9]},
    {"id": "shoe6", "name": "Kids Light-Up Sneakers", "brand": "PlaySteps", "price": 45.00, "image_url": "/images/shoe6.jpg", "description": "Fun and flashy for the little ones.", "sizes_available": [1, 2, 3, 4, 5]},
]

# A single global cart for demonstration purposes.
# In a real multi-user application, this would be stored per user session or in a database.
cart_items = [] # Stores dicts: {"product_id", "name", "price", "image_url", "quantity"}

# Stores completed orders.
orders_db = [] # Stores dicts: {"order_id", "items": [], "total_amount", "timestamp", "status"}

# --- Helper Functions ---
def get_product_by_id(product_id):
    """Utility to find a product by its ID."""
    return next((p for p in products_db if p['id'] == product_id), None)

def get_cart_item_index(product_id):
    """Utility to find the index of a product in the cart."""
    for i, item in enumerate(cart_items):
        if item['product_id'] == product_id:
            return i
    return -1

# --- API Endpoints ---

# Health Check (useful for deployment monitoring)
@app.route('/api/health', methods=['GET'])
def health_check():
    """Provides a simple health status of the API."""
    return jsonify({"status": "ok", "message": "Backend API is running"}), 200

# Products API
@app.route('/api/products', methods=['GET'])
def get_products():
    """
    Retrieves a list of all available products.
    Returns: JSON array of product objects.
    """
    return jsonify(products_db)

@app.route('/api/products/<string:product_id>', methods=['GET'])
def get_product_details(product_id):
    """
    Retrieves details for a specific product by its ID.
    Args:
        product_id (str): The unique identifier of the product.
    Returns: JSON object of the product or a 404 error if not found.
    """
    product = get_product_by_id(product_id)
    if product:
        return jsonify(product)
    return jsonify({"message": "Product not found"}), 404

# Cart API
@app.route('/api/cart', methods=['GET'])
def get_cart():
    """
    Retrieves the current contents of the shopping cart.
    Returns: JSON array of cart item objects.
    """
    return jsonify(cart_items)

@app.route('/api/cart', methods=['POST'])
def add_to_cart():
    """
    Adds a product to the cart or updates the quantity if it's already present.
    Expects JSON body: {"product_id": "...", "quantity": N}
    Returns: Updated cart contents or an error.
    """
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity')

    # Basic input validation
    if not product_id or not isinstance(quantity, int) or quantity <= 0:
        return jsonify({"message": "Invalid product_id or quantity (must be positive integer)"}), 400

    product = get_product_by_id(product_id)
    if not product:
        return jsonify({"message": "Product not found"}), 404

    cart_index = get_cart_item_index(product_id)

    if cart_index != -1:
        # Item already in cart, update quantity
        cart_items[cart_index]['quantity'] += quantity
    else:
        # Add new item to cart with relevant product details
        cart_items.append({
            "product_id": product['id'],
            "name": product['name'],
            "price": product['price'], # Store current price
            "image_url": product['image_url'],
            "quantity": quantity
        })
    return jsonify(cart_items), 200

@app.route('/api/cart', methods=['PUT'])
def update_cart_item_quantity():
    """
    Updates the quantity of a specific product in the cart.
    If quantity is 0, the item is removed.
    Expects JSON body: {"product_id": "...", "quantity": N}
    Returns: Updated cart contents or an error.
    """
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity')

    # Basic input validation
    if not product_id or not isinstance(quantity, int) or quantity < 0:
        return jsonify({"message": "Invalid product_id or quantity (must be non-negative integer)"}), 400

    cart_index = get_cart_item_index(product_id)
    if cart_index == -1:
        return jsonify({"message": "Product not in cart"}), 404

    if quantity == 0:
        # If new quantity is 0, remove the item from the cart
        del cart_items[cart_index]
    else:
        cart_items[cart_index]['quantity'] = quantity
        
    return jsonify(cart_items), 200

@app.route('/api/cart', methods=['DELETE'])
def remove_from_cart():
    """
    Removes a specific product from the cart.
    Expects JSON body: {"product_id": "..."}
    Returns: Message indicating removal and updated cart contents or an error.
    """
    data = request.get_json()
    product_id = data.get('product_id')

    if not product_id:
        return jsonify({"message": "Missing product_id"}), 400

    cart_index = get_cart_item_index(product_id)
    if cart_index == -1:
        return jsonify({"message": "Product not in cart"}), 404

    del cart_items[cart_index]
    return jsonify({"message": "Item removed from cart", "cart": cart_items}), 200

# Orders API
@app.route('/api/orders', methods=['POST'])
def create_order():
    """
    Creates a new order from the current cart contents.
    Clears the cart upon successful order creation.
    Returns: Details of the created order or an error if the cart is empty.
    """
    if not cart_items:
        return jsonify({"message": "Cart is empty, cannot create order"}), 400

    order_id = str(uuid.uuid4()) # Generate a unique order ID
    total_amount = sum(item['price'] * item['quantity'] for item in cart_items)
    
    # Store a snapshot of the cart items at the time of order creation.
    # This prevents issues if product prices change later.
    order_snapshot_items = [{
        "product_id": item['product_id'],
        "name": item['name'],
        "price_at_order": item['price'], # Capture price at time of order
        "quantity": item['quantity'],
        "image_url": item['image_url'] # Store image URL for order history display
    } for item in cart_items]

    new_order = {
        "order_id": order_id,
        "items": order_snapshot_items,
        "total_amount": round(total_amount, 2), # Round to two decimal places
        "timestamp": datetime.now().isoformat(), # ISO format for easy parsing
        "status": "pending" # Initial status
    }
    orders_db.append(new_order) # Add the new order to our in-memory database

    # Clear the cart after creating the order
    cart_items.clear()

    return jsonify({"message": "Order created successfully", "order": new_order}), 201

# --- Instructions to run this Flask application locally ---
# This __name__ == '__main__' block is typically used for direct execution of the file.
# As per project requirements, the deliverable should not automatically start the service,
# but it's good practice to show how one would run it.
if __name__ == '__main__':
    # To run this Flask application for development:
    # 1. Ensure you have Flask installed: `pip install Flask`
    # 2. Save this code as `app.py` (e.g., in `deliverables/shadow_cabinet_backend_api/app.py`).
    # 3. Navigate to the directory containing `app.py` in your terminal.
    # 4. Set the Flask app environment variable: `export FLASK_APP=app.py` (Linux/macOS)
    #    or `$env:FLASK_APP="app.py"` (PowerShell) / `set FLASK_APP=app.py` (CMD)
    # 5. Run the app: `flask run`
    #    (By default, it will run on http://127.0.0.1:5000)
    # For a production setup, use a WSGI server like Gunicorn (e.g., `gunicorn -w 4 app:app`).
    
    # The actual app.run() call is commented out to adhere to the non-startup requirement.
    # If you uncomment this line and run `python app.py`, it will start the development server.
    # app.run(debug=True, host='0.0.0.0', port=5000)
    pass