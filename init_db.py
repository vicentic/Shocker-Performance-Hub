import sqlite3
from werkzeug.security import generate_password_hash

def create_database():
    conn = sqlite3.connect('shocker_hoops.db')
    cursor = conn.cursor()

    # --- DROP TABLES IF THEY EXIST ---
    cursor.executescript('''
        DROP TABLE IF EXISTS Performance_Log;
        DROP TABLE IF EXISTS Practice_Sessions;
        DROP TABLE IF EXISTS Drills;
        DROP TABLE IF EXISTS Players;
        DROP TABLE IF EXISTS Users;
    ''')

    # --- CREATE TABLES ---
    # 1. Users Table
    cursor.execute('''
    CREATE TABLE Users (
        User_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Name TEXT NOT NULL,
        Email TEXT NOT NULL UNIQUE,
        Password_Hash TEXT NOT NULL,
        Role TEXT
    );
    ''')

    # 2. Players Table
    cursor.execute('''
    CREATE TABLE Players (
        Player_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Name TEXT NOT NULL,
        Position TEXT,
        Jersey_Number INTEGER
    );
    ''')

    # 3. Drills Table
    cursor.execute('''
    CREATE TABLE Drills (
        Drill_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Name TEXT NOT NULL UNIQUE,
        Category TEXT,
        Measurement TEXT
    );
    ''')

    # 4. Practice_Sessions Table
    cursor.execute('''
    CREATE TABLE Practice_Sessions (
        Session_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Session_Date TEXT NOT NULL,
        User_ID INTEGER,
        Location TEXT,
        FOREIGN KEY(User_ID) REFERENCES Users(User_ID)
    );
    ''')

    # 5. Performance_Log Table
    cursor.execute('''
    CREATE TABLE Performance_Log (
        Log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Player_ID INTEGER,
        Drill_ID INTEGER,
        Session_ID INTEGER,
        Result TEXT NOT NULL,
        FOREIGN KEY(Player_ID) REFERENCES Players(Player_ID),
        FOREIGN KEY(Drill_ID) REFERENCES Drills(Drill_ID),
        FOREIGN KEY(Session_ID) REFERENCES Practice_Sessions(Session_ID)
    );
    ''')

    # --- INSERT SAMPLE DATA ---
    print("Inserting sample data...")

    # 1. Users (Coaches and Staff)
    pw_hash = generate_password_hash("password123")
    users = [
        ('Paul Mills', 'pmills@wichita.edu', pw_hash, 'Head Coach'),
        ('Kenton Paulino', 'kpaulino@wichita.edu', pw_hash, 'Assistant Coach'),
        ('TJ Cleveland', 'tjcleveland@wichita.edu', pw_hash, 'Assistant Coach'),
        ('Quincy Acy', 'qacy@wichita.edu', pw_hash, 'Assistant Coach'),
        ('Iain Laymon', 'ilaymon@wichita.edu', pw_hash, 'Director of Ops'),
        ('Xavier Holland', 'xholland@wichita.edu', pw_hash, 'Player Dev'),
        ('Ryan Hillard', 'rhillard@wichita.edu', pw_hash, 'Special Assistant'),
        ('Graduate Assistant', 'ga@wichita.edu', pw_hash, 'GA'),
        ('Video Coordinator', 'video@wichita.edu', pw_hash, 'Video'),
        ('Student Manager', 'manager@wichita.edu', pw_hash, 'Manager')
    ]
    cursor.executemany('INSERT INTO Users (Name, Email, Password_Hash, Role) VALUES (?, ?, ?, ?)', users)

    # 2. Players
    players = [
        ('Xavier Bell', 'G', 1),
        ('Harlond Beverly', 'G', 20),
        ('Quincy Ballard', 'C', 15),
        ('Colby Rogers', 'G', 4),
        ('Isaac Abidde', 'F', 5),
        ('Dalen Ridgnal', 'F', 10),
        ('Ronnie DeGray III', 'F', 12),
        ('Bijan Cortes', 'G', 3),
        ('Joy Ighovodja', 'G', 24),
        ('Jacob Germany', 'C', 23),
        ('Kenny Pohto', 'F', 11),
        ('Trevor McBride', 'G', 14)
    ]
    cursor.executemany('INSERT INTO Players (Name, Position, Jersey_Number) VALUES (?, ?, ?)', players)

    # 3. Drills
    drills = [
        ('Star Shooting', 'Shooting', 'Makes / 25'),
        ('Laker Drill', 'Conditioning', 'Seconds'),
        ('Free Throws (100)', 'Shooting', 'Makes / 100'),
        ('Lane Agility', 'Agility', 'Seconds'),
        ('3/4 Court Sprint', 'Speed', 'Seconds'),
        ('Box Drill', 'Defense', 'Seconds'),
        ('Mikan Drill', 'Finishing', 'Makes / 1 min'),
        ('Elbow Jumpers', 'Shooting', 'Makes / 10'),
        ('Post Hook Left', 'Finishing', 'Makes / 10'),
        ('Post Hook Right', 'Finishing', 'Makes / 10'),
        ('Defensive Slides', 'Defense', 'Seconds')
    ]
    cursor.executemany('INSERT INTO Drills (Name, Category, Measurement) VALUES (?, ?, ?)', drills)

    # 4. Practice Sessions
    sessions = [
        ('2025-10-01 14:00:00', 1, 'Koch Arena'),
        ('2025-10-02 14:00:00', 2, 'Koch Arena'),
        ('2025-10-03 09:00:00', 1, 'Practice Gym'),
        ('2025-10-05 15:00:00', 3, 'Koch Arena'),
        ('2025-10-06 14:00:00', 8, 'Koch Arena'), # Logged by GA
        ('2025-10-08 14:00:00', 1, 'Koch Arena'),
        ('2025-10-10 10:00:00', 2, 'Weight Room'),
        ('2025-10-12 14:00:00', 4, 'Koch Arena'),
        ('2025-10-15 18:00:00', 1, 'Koch Arena'),
        ('2025-10-20 14:00:00', 8, 'Practice Gym')
    ]
    cursor.executemany('INSERT INTO Practice_Sessions (Session_Date, User_ID, Location) VALUES (?, ?, ?)', sessions)

    # 5. Performance Logs
    logs = [
        (1, 1, 1, '18'), (2, 1, 1, '20'), (3, 1, 1, '15'), # Session 1, Star Shooting
        (1, 3, 2, '85'), (2, 3, 2, '90'), (4, 3, 2, '92'), # Session 2, Free Throws
        (3, 7, 3, '22'), (10, 7, 3, '20'), (5, 7, 3, '18'), # Session 3, Mikan Drill
        (1, 4, 4, '10.5'), (2, 4, 4, '10.2'), (8, 4, 4, '9.8'), # Session 4, Lane Agility
        (4, 1, 5, '21'), (1, 1, 5, '19'), (8, 1, 5, '20'), # Session 5, Star Shooting
        (3, 11, 6, '30'), (10, 11, 6, '32'), (5, 11, 6, '28'), # Session 6, Def Slides
        (1, 3, 8, '88'), (4, 3, 8, '94'), (2, 3, 8, '91'), # Session 8, Free Throws
        (1, 1, 9, '22'), (4, 1, 9, '23'), (2, 1, 9, '21'), # Session 9, Star Shooting
        (6, 2, 10, '45'), (7, 2, 10, '48'), (5, 2, 10, '50'), # Session 10, Laker Drill
        (1, 4, 10, '10.4'), (8, 4, 10, '9.6') # Session 10, Lane Agility
    ]
    cursor.executemany('INSERT INTO Performance_Log (Player_ID, Drill_ID, Session_ID, Result) VALUES (?, ?, ?, ?)', logs)

    conn.commit()
    print("Database 'shocker_hoops.db' created successfully with 5 tables and 50+ rows of data.")
    conn.close()

if __name__ == "__main__":
    create_database()
