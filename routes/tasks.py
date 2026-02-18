"""
Task management routes for CloudQuest Task Manager
"""
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db, Task
from routes import tasks_bp


@tasks_bp.route('/')
@tasks_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Display the user's task dashboard.
    Shows all tasks for the current user with filtering options.
    """
    # Get filter parameters
    filter_status = request.args.get('status', '')
    filter_priority = request.args.get('priority', '')
    
    # Build query for current user's tasks
    query = Task.query.filter_by(user_id=current_user.id)
    
    # Apply filters
    if filter_status and filter_status in ['pending', 'completed']:
        query = query.filter_by(status=filter_status)
    
    if filter_priority and filter_priority in ['low', 'medium', 'high']:
        query = query.filter_by(priority=filter_priority)
    
    # Order by created_at descending (newest first)
    tasks = query.order_by(Task.created_at.desc()).all()
    
    # Calculate statistics
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t.status == 'completed')
    pending_tasks = total_tasks - completed_tasks
    
    return render_template('dashboard.html',
                         tasks=tasks,
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         pending_tasks=pending_tasks,
                         filter_status=filter_status,
                         filter_priority=filter_priority)


@tasks_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_task():
    """
    Handle adding a new task.
    
    GET: Show task creation form
    POST: Process task creation form submission
    """
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        priority = request.form.get('priority', 'medium')
        due_date_str = request.form.get('due_date', '').strip()
        
        # Validation
        if not title:
            flash('Title is required.', 'danger')
            return render_template('task_form.html', task=None, action='Add')
        
        # Parse due date
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format. Please use YYYY-MM-DD.', 'danger')
                return render_template('task_form.html', task=None, action='Add')
        
        # Create new task
        task = Task(
            user_id=current_user.id,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            status='pending'
        )
        
        try:
            db.session.add(task)
            db.session.commit()
            flash('Task created successfully!', 'success')
            return redirect(url_for('tasks.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while creating the task. Please try again.', 'danger')
            return render_template('task_form.html', task=None, action='Add')
    
    return render_template('task_form.html', task=None, action='Add')


@tasks_bp.route('/edit/<int:task_id>', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """
    Handle editing an existing task.
    
    GET: Show task edit form
    POST: Process task edit form submission
    """
    task = Task.query.get_or_404(task_id)
    
    # Ensure task belongs to current user
    if task.user_id != current_user.id:
        abort(403)
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        priority = request.form.get('priority', 'medium')
        due_date_str = request.form.get('due_date', '').strip()
        
        # Validation
        if not title:
            flash('Title is required.', 'danger')
            return render_template('task_form.html', task=task, action='Edit')
        
        # Parse due date
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format. Please use YYYY-MM-DD.', 'danger')
                return render_template('task_form.html', task=task, action='Edit')
        
        # Update task
        task.title = title
        task.description = description
        task.priority = priority
        task.due_date = due_date
        
        try:
            db.session.commit()
            flash('Task updated successfully!', 'success')
            return redirect(url_for('tasks.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the task. Please try again.', 'danger')
            return render_template('task_form.html', task=task, action='Edit')
    
    return render_template('task_form.html', task=task, action='Edit')


@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
@login_required
def delete_task(task_id):
    """
    Handle deleting a task.
    Only accepts POST requests to prevent accidental deletion.
    """
    task = Task.query.get_or_404(task_id)
    
    # Ensure task belongs to current user
    if task.user_id != current_user.id:
        abort(403)
    
    try:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the task. Please try again.', 'danger')
    
    return redirect(url_for('tasks.dashboard'))


@tasks_bp.route('/toggle/<int:task_id>', methods=['POST'])
@login_required
def toggle_task_status(task_id):
    """
    Toggle task status between pending and completed.
    Only accepts POST requests.
    """
    task = Task.query.get_or_404(task_id)
    
    # Ensure task belongs to current user
    if task.user_id != current_user.id:
        abort(403)
    
    # Toggle status
    task.status = 'completed' if task.status == 'pending' else 'pending'
    
    try:
        db.session.commit()
        status_message = 'completed' if task.status == 'completed' else 'pending'
        flash(f'Task marked as {status_message}!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating the task. Please try again.', 'danger')
    
    return redirect(url_for('tasks.dashboard'))
