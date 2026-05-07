import psycopg2
import psycopg2.extras 
from flask import Flask, render_template,session,request,flash,url_for,redirect

app = Flask(__name__)
app.secret_key = 'secret_key_for_msa'

def get_db_connection():
    return psycopg2.connect(host="localhost", database="Music Streaming Application", user="postgres", password="postgres")



# LOGIN PAGE
@app.route("/login")
def login_selection():
    return render_template("login_selection.html")

# USER LOGIN
@app.route("/login/user", methods=["GET", "POST"])
def login_user():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session['user_id'] = user['user_id']
            session['role'] = 'user'
            session['name'] = user['name']
            return redirect(url_for('home')) 
        
        flash("Invalid user credentials")
    return render_template("login_user.html")

# ARTIST LOGIN
@app.route("/login/artist", methods=["GET", "POST"])
def login_artist():
    if request.method == "POST":
        name = request.form.get("name")
        password = request.form.get("password")
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM artists WHERE name = %s AND password = %s", (name, password))
        artist = cur.fetchone()
        cur.close()
        conn.close()

        if artist:
            session['artist_id'] = artist['artist_id']
            session['role'] = 'artist'
            session['name'] = artist['name']
            return redirect(url_for('home')) 
        
    return render_template("login_artist.html")

# ADMIN LOGIN
@app.route("/login/admin", methods=["GET", "POST"])
def login_admin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
       
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, password))
        admin = cur.fetchone()
        cur.close()
        conn.close()

        if admin:
            session['role'] = 'admin'
            return redirect(url_for('home'))
            
    return render_template("login_admin.html")

# SIGN UP - PAGE

@app.route("/signup")
def signup_selection():
    return render_template("signup_selection.html")

# USER SIGNUP
@app.route("/signup/user", methods=["GET", "POST"])
def signup_user():
    if request.method == "POST":
        name, email, password = request.form.get("name"), request.form.get("email"), request.form.get("password")
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT 1 FROM users WHERE email = %s", (email,))
            if cur.fetchone():
                flash("Email already registered!")
                return redirect("/signup/user")
            cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
            conn.commit()
            return redirect("/login/user")
        finally:
            cur.close()
            conn.close()
    return render_template("signup_user.html")

# ARTIST SIGNUP
@app.route("/signup/artist", methods=["GET", "POST"])
def signup_artist():
    if request.method == "POST":
        name, password, photo = request.form.get("name"), request.form.get("password"), request.form.get("photo")
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO artists (name, password, photo) VALUES (%s, %s, %s)", (name, password, photo))
            conn.commit()
            return redirect("/login/artist")
        except:
            flash("Artist name already taken.")
            return redirect("/signup/artist")
        finally:
            cur.close()
            conn.close()
    return render_template("signup_artist.html")

# ADMIN SIGNUP
@app.route("/signup/admin", methods=["GET", "POST"])
def signup_admin():
    if request.method == "POST":
        name, password, key = request.form.get("name"), request.form.get("password"), request.form.get("admin_key")
        if key != "ADMIN":
            flash("Invalid Registration Key")
            return redirect("/signup/admin")
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO admins (name, password) VALUES (%s, %s)", (name, password))
            conn.commit()
            return redirect("/login/admin")
        finally:
            cur.close()
            conn.close()
    return render_template("signup_admin.html")


# LOG OUT

@app.route("/logout")
def logout():
    
    session.clear()
    
    return redirect(url_for('login_selection')) 

# Home Page
@app.route("/")
def home():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'

    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']



    
    
    # 1. Explore Songs (Limit 5)
    cur.execute("SELECT * FROM artists_names_songs ORDER BY RANDOM() LIMIT 5")
    explore_songs = cur.fetchall()
    
    # 2. Explore Artists (Limit 5)
    cur.execute("SELECT * FROM artists ORDER BY RANDOM() LIMIT 5")
    explore_artists = cur.fetchall()
    
    # 3. Your Picks (Simulated personalized logic)
    cur.execute("SELECT * FROM recently_listened WHERE user_id = %s LIMIT 4",(session.get('user_id'),))
    your_picks = cur.fetchall()
    
    
    
    
    
    cur.close()
    conn.close()

    
    return render_template("home.html", 
                           user_id=session.get('user_id'),
                           artist_id=session.get('artist_id'),
                           admin_id=session.get('admin_id'),
                           role=session.get('role'),
                           name=session.get('name'),subscription_type = sub_type,
                           explore_songs=explore_songs, 
                           explore_artists=explore_artists, 
                           your_picks=your_picks)





# ALL SONGS DISPLAY PAGE
@app.route("/songs")
def show_songs():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    cur.execute("SELECT * FROM artists_names_songs")
    all_songs = cur.fetchall()
    
    cur.close()
    conn.close()
   
    return render_template("songs.html",songs = all_songs,subscription_type = sub_type,show_search = True)


# PARTICULAR SONG

@app.route("/songs/<int:song_id>")
def song_page(song_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    

    cur.execute("SELECT * FROM artists_names_songs WHERE song_id = %s", (song_id,))
    song = cur.fetchone()

    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    # Related songs
    cur.execute("SELECT songid FROM get_related_songs(%s) LIMIT 3",(song_id,))
    related_songs = cur.fetchall()
    search_song_list = []
    for i in related_songs:
            cur.execute("SELECT * FROM artists_names_songs WHERE song_id = %s",(i[0],))
            songs = cur.fetchone()
            search_song_list.append(songs)
        
    # User playlists
    user_playlists = []
    if session.get('user_id'):
        cur.execute("SELECT playlist_id, name FROM user_playlist WHERE user_id = %s", (session['user_id'],))
        user_playlists = cur.fetchall()
  
    
    cur.close()
    conn.close() 
    
    return render_template("song_detail.html", song=song,subscription_type = sub_type,related_songs = search_song_list,playlists = user_playlists)


# Toggle Access

@app.route("/toggle_access/<int:song_id>", methods=["POST"])
def toggle_access(song_id):

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    
    # Get current song name
    cur.execute("SELECT title,artist FROM artists_names_songs WHERE song_id = (%s)",(song_id,))
    ans = cur.fetchone()
    cur.execute("SELECT toggle_song_access(%s, %s)", (ans['title'], ans['artist']))
    conn.commit()
    
    
    
    cur.close()
    conn.close()
    
    
    return redirect(url_for('song_page', song_id=song_id))

# Search Song

@app.route("/search")
def search():
    query = request.args.get('query')
    if query:
       
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        
        cur.execute("SELECT song_id FROM search_song(%s)", (f'%{query}%',))
        results = cur.fetchall()

        search_song_list = []
        for i in results:
            cur.execute("SELECT * FROM artists_names_songs WHERE song_id = %s",(i[0],))
            songs = cur.fetchone()
            search_song_list.append(songs)

        


        cur.close()
        conn.close()
        
    return render_template("songs.html",songs=search_song_list,query = query)

# ALL ARTISTS

@app.route("/artists")
def show_artists():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    cur.execute("SELECT * FROM artists")
    all_artists = cur.fetchall()
    
    cur.close()
    conn.close()

    return render_template("artists.html",artist = all_artists,subscription_type = sub_type)



# PARTICULAR ARTISTS
@app.route("/artists/<string:name>")
def artist_songs_page(name):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    
    cur.execute("SELECT * FROM artist_songs(%s)", (name,))
    songs = cur.fetchall()
    
    cur.close()
    conn.close()  
   
    return render_template("songs.html", songs=songs,subscription_type = sub_type)


# TOP 10 ARTISTS

@app.route("/top10_artist")
def top10_artist():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    cur.execute("SELECT * FROM top_10_artists")
    top_10_artist = cur.fetchall()
    
    cur.close()
    conn.close()

    return render_template("top10_artist.html",top_artists = top_10_artist,subscription_type = sub_type)

# USER PLAYLISTS

@app.route("/user/<int:user_id>/playlist")
def user_playlist(user_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
   
    query = """
        SELECT * 
        FROM user_playlist
        WHERE user_id = %s
    """
    cur.execute(query, (user_id,))
    user_songs = cur.fetchall()
    
    cur.close()
    conn.close()

    return render_template("user_playlist.html", all_user_playlist=user_songs,subscription_type = sub_type)

# USER PLAYLIST SONGS

@app.route("/user/<int:user_id>/playlist/<int:playlist_id>/songs")
def view_user_playlist(user_id, playlist_id): 
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    

    cur.execute("SELECT song_id FROM user_playlist_song WHERE playlist_id = %s", (playlist_id,))
    user_playlist_songs = cur.fetchall()

    search_song_list = []
    for i in user_playlist_songs:
            cur.execute("SELECT * FROM artists_names_songs WHERE song_id = %s",(i[0],))
            songs = cur.fetchone()
            search_song_list.append(songs)

   
    
    cur.close()
    conn.close()

    return render_template("songs.html", songs=search_song_list,subscription_type = sub_type)


# CREATE PLAYLIST

@app.route("/create_playlist", methods=["POST"])
def create_playlist():
    

    playlist_name = request.form.get('playlist_name')
    user_id = session['user_id']

    conn = get_db_connection()
    cur = conn.cursor()

    
        
    cur.execute("INSERT INTO user_playlist (user_id,name) VALUES (%s, %s)", (user_id, playlist_name))
    conn.commit()
            
   
    cur.close()
    conn.close()

    return redirect(url_for('user_playlist',user_id = session['user_id']))

# ADD SONGS TO USER PLAYLIST

@app.route("/add_to_playlist", methods=["POST"])
def add_to_playlist():
    song_id = request.form.get('song_id')
    playlist_id = request.form.get('playlist_id')
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
       
          
            cur.execute("INSERT INTO user_playlist_song (playlist_id, song_id) VALUES (%s, %s)", (playlist_id, song_id))
            conn.commit()
            flash("Successfully added to playlist!", "success")
    finally:
        cur.close()
        conn.close()
        
    return redirect(url_for('view_user_playlist',user_id = session.get('user_id') , playlist_id = playlist_id))

# GLOBAL PLAYLIST

@app.route("/gplaylist")
def global_playlist():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'
    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    cur.execute("SELECT * FROM global_playlist")
    global_playlist = cur.fetchall()
    
    cur.close()
    conn.close()

    return render_template("global_playlist.html", gplaylist=global_playlist,subscription_type = sub_type)

# PARTICULAR GLOBAL PLAYLIST 
@app.route("/gplaylist/<int:gplaylist_id>")
def view_playlist(gplaylist_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    sub_type = 'Premium'

    if session.get('user_id'):
        user_id = session.get('user_id')
        cur.execute("SELECT subscription_type FROM users WHERE user_id = %s", (user_id,))
        user_data = cur.fetchone()
        sub_type = user_data['subscription_type']
    
    
    cur.execute("SELECT * FROM gplaylist_and_songs WHERE gplaylist_id = %s", (gplaylist_id,))
    all_songs = cur.fetchall()
    
    cur.close()
    conn.close() 
    
    return render_template("songs.html", songs=all_songs,subscription_type=sub_type)


# Subscription
@app.route("/subscription")
def subscription():

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute("SELECT * FROM subscription WHERE type != 'Free'")
    subscription = cur.fetchall()
    
    cur.close()
    conn.close() 
    
    return render_template("subscription.html",sub = subscription)


# Payment Process
@app.route("/subscribe_premium", methods=["POST"])
def subscribe_premium():
    if 'user_id' not in session:
        flash("Please log in to upgrade!")
        return redirect(url_for('login_user'))

    user_id = session['user_id']
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
       
        cur.execute("UPDATE users SET subscription_type = 'Premium' WHERE user_id = %s", (user_id,))
        conn.commit()
       
    
    except Exception as e:
        conn.rollback()
    
    finally:
        cur.close()
        conn.close()
        
    return redirect(url_for('home'))



app.run(debug=True)