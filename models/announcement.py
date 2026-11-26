
from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db_connection
from flask import session

announcement_bp = Blueprint(
    'announcement',
    __name__
)


# Display all announcements
@announcement_bp.route('/announcements')
def announcements():

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT *
        FROM announcements
        ORDER BY created_at DESC
    """)

    announcements = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        'announcements.html',
        announcements=announcements
    )


# Add a new announcement
@announcement_bp.route('/admin/announcements/add', methods=['GET', 'POST'])
def add_announcement():

    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.login'))

    if request.method == 'POST':

        title = request.form['title']
        content = request.form['content']

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO announcements (title, content)
            VALUES (%s, %s)
        """, (title, content))

        conn.commit()

        cur.close()
        conn.close()

        flash('Announcement added successfully!', 'success')

        return redirect(url_for('admin.dashboard'))

    return render_template('add_announcement.html')


# Edit an announcement
@announcement_bp.route('/admin/announcements/edit/<int:id>', methods=['GET', 'POST'])
def edit_announcement(id):

    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.login'))

    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':

        title = request.form['title']
        content = request.form['content']

        cur.execute("""
            UPDATE announcements
            SET title = %s, content = %s
            WHERE id = %s
        """, (title, content, id))

        conn.commit()

        cur.close()
        conn.close()

        flash('Announcement updated successfully!', 'success')

        return redirect(url_for('admin.dashboard'))

    cur.execute("""
        SELECT *
        FROM announcements
        WHERE id = %s
    """, (id,))

    announcement = cur.fetchone()

    cur.close()
    conn.close()

    if announcement is None:
        flash('Announcement not found!', 'danger')
        return redirect(url_for('admin.dashboard'))

    return render_template(
        'edit_announcement.html',
        announcement=announcement
    )


# Delete an announcement
@announcement_bp.route('/admin/announcements/delete/<int:id>', methods=['POST'])
def delete_announcement(id):

    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.login'))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM announcements
        WHERE id = %s
    """, (id,))

    conn.commit()

    cur.close()
    conn.close()

    flash('Announcement deleted successfully!', 'success')

    return redirect(url_for('admin.dashboard'))
