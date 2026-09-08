from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from app.models import Category, Product

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    categories = Category.query.all()
    featured_products = Product.query.filter_by(is_featured=True).limit(8).all()
    return render_template('index.html', 
                           categories=categories, 
                           featured_products=featured_products)

@main_bp.route('/category/<slug>')
def category(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()
    products = Product.query.filter_by(category_id=category.id).all()
    return render_template('category.html', category=category, products=products)

@main_bp.route('/product/<slug>')
def product(slug):
    product = Product.query.filter_by(slug=slug).first_or_404()
    return render_template('product.html', product=product)

@main_bp.route('/about')
def about():
    categories = Category.query.all()
    return render_template('about.html', categories=categories)

@main_bp.route('/location')
def location():
    categories = Category.query.all()
    return render_template('location.html', categories=categories)

# ========== FIX: Contact Page with POST ==========
@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    categories = Category.query.all()
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # For now, just show success message
        # You can add email sending here later
        flash('Thank you for your message! We will get back to you soon.', 'success')
        return redirect(url_for('main.contact'))
    
    return render_template('contact.html', categories=categories)