from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import db, Category, Product, ProductImage
from app.utils import save_image, delete_image
from functools import wraps
import os

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Please login first', 'error')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        from app.config import Config
        if username == Config.ADMIN_USERNAME and password == Config.ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Login successful!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('admin/login.html')


@admin_bp.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin.login'))


@admin_bp.route('/')
@admin_required
def dashboard():
    total_products = Product.query.count()
    total_categories = Category.query.count()
    featured_products = Product.query.filter_by(is_featured=True).count()
    
    return render_template('admin/dashboard.html', 
                         total_products=total_products,
                         total_categories=total_categories,
                         featured_products=featured_products)


@admin_bp.route('/products')
@admin_required
def products():
    products = Product.query.all()
    return render_template('admin/products.html', products=products)


@admin_bp.route('/products/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    categories = Category.query.all()
    
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            category_id = request.form.get('category_id')
            price = request.form.get('price')
            description = request.form.get('description')
            material = request.form.get('material')
            color = request.form.get('color')
            size = request.form.get('size')
            stock_quantity = request.form.get('stock_quantity', 0)
            is_featured = True if request.form.get('is_featured') else False
            
            product = Product(
                name=name,
                slug=name.lower().replace(' ', '-'),
                category_id=category_id,
                price=float(price),
                description=description,
                material=material,
                color=color,
                size=size,
                stock_quantity=int(stock_quantity),
                is_featured=is_featured
            )
            
            db.session.add(product)
            db.session.flush()
            
            images = request.files.getlist('images')
            if images:
                for i, image in enumerate(images):
                    if image and image.filename:
                        filename = save_image(image, 'products')
                        product_image = ProductImage(
                            product_id=product.id,
                            image_url=filename,
                            is_primary=(i == 0)
                        )
                        db.session.add(product_image)
            
            db.session.commit()
            flash('Product added successfully!', 'success')
            return redirect(url_for('admin.products'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('admin/add_product.html', categories=categories)


@admin_bp.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    categories = Category.query.all()
    
    if request.method == 'POST':
        try:
            product.name = request.form.get('name')
            product.slug = product.name.lower().replace(' ', '-')
            product.category_id = request.form.get('category_id')
            product.price = float(request.form.get('price'))
            product.description = request.form.get('description')
            product.material = request.form.get('material')
            product.color = request.form.get('color')
            product.size = request.form.get('size')
            product.stock_quantity = int(request.form.get('stock_quantity', 0))
            product.is_featured = True if request.form.get('is_featured') else False
            
            images = request.files.getlist('images')
            if images:
                for i, image in enumerate(images):
                    if image and image.filename:
                        filename = save_image(image, 'products')
                        product_image = ProductImage(
                            product_id=product.id,
                            image_url=filename,
                            is_primary=(i == 0 and not product.images)
                        )
                        db.session.add(product_image)
            
            db.session.commit()
            flash('Product updated successfully!', 'success')
            return redirect(url_for('admin.products'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('admin/edit_product.html', product=product, categories=categories)


@admin_bp.route('/products/delete/<int:product_id>')
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    try:
        for image in product.images:
            delete_image(image.image_url)
        
        db.session.delete(product)
        db.session.commit()
        flash('Product deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('admin.products'))


@admin_bp.route('/categories')
@admin_required
def categories():
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)


@admin_bp.route('/categories/add', methods=['GET', 'POST'])
@admin_required
def add_category():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        try:
            category = Category(
                name=name,
                slug=name.lower().replace(' ', '-'),
                description=description
            )
            
            image = request.files.get('image')
            if image and image.filename:
                filename = save_image(image, 'categories')
                category.image_url = filename
            
            db.session.add(category)
            db.session.commit()
            flash('Category added successfully!', 'success')
            return redirect(url_for('admin.categories'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('admin/add_category.html')


@admin_bp.route('/categories/edit/<int:category_id>', methods=['GET', 'POST'])
@admin_required
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            description = request.form.get('description')
            
            if name:
                category.name = name
                category.slug = name.lower().replace(' ', '-')
                category.description = description
            
            image = request.files.get('image')
            if image and image.filename:
                if category.image_url:
                    delete_image(category.image_url)
                filename = save_image(image, 'categories')
                category.image_url = filename
            
            db.session.commit()
            flash('Category updated successfully!', 'success')
            return redirect(url_for('admin.categories'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('admin/edit_category.html', category=category)


@admin_bp.route('/categories/delete/<int:category_id>')
@admin_required
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    
    try:
        # Check if category has products
        if category.products:
            flash('Cannot delete category with products. Delete products first.', 'error')
            return redirect(url_for('admin.categories'))
        
        # Delete category image
        if category.image_url:
            delete_image(category.image_url)
        
        db.session.delete(category)
        db.session.commit()
        flash('Category deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('admin.categories'))