import pandas as pd
from io import StringIO
import sqlite3

# 1. SETUP THE DATA
data_csv = """Game_Name,Genre,Year_Released,Year_Shutdown,Budget_Tier,Monetization_Model,Primary_Reason,Critical_Flaw,Community_Verdict,Hype_vs_Reality_Gap
Concord,Hero Shooter,2024,2024,AAA,Premium Entry + Cosmetics,Market Saturation,Generic character design and lack of distinct identity,bored ignored dead-on-arrival,9
The Day Before,Survival MMO,2023,2023,Indie (Fake AAA),Upfront Purchase,Deceptive Marketing,Game features shown in trailers did not exist,scam broken empty,10
Anthem,Looter Shooter,2019,2021,AAA,Live Service,Technical Issues,Empty endgame and repetitive mission structure,disappointed unfinished bricking-consoles,8
Babylon's Fall,Action RPG,2022,2023,AA,Premium + Microtransactions,Visual Style,Unappealing graphics and tedious gameplay loop,ugly tedious cash-grab,6
LawBreakers,Arena Shooter,2017,2018,AA,Upfront Purchase,Bad Timing,Released directly against Overwatch with no unique hook,forgotten generic skill-gap,5
Marvel's Avengers,Action Brawler,2020,2023,AAA,Live Service,Identity Crisis,Forced live-service elements into a single-player story,repetitive greedy soulless,7
Battleborn,Hero Shooter,2016,2021,AAA,Upfront Purchase,Competition,Overshadowed completely by Overwatch launch window,unlucky poor-timing confusing-art,5
E.T. The Extra-Terrestrial,Adventure,1982,1983,Low,Upfront Purchase,Quality Control,Developed in only 5 weeks leading to broken logic,unplayable confusing trash,2
SimCity (2013),City Builder,2013,N/A,AAA,Upfront Purchase,DRM Policy,Always-online requirement prevented people from playing,frustrating arrogance disconnected,9
Artifact,Card Game,2018,2021,AAA,Pay-per-card,Economy Model,Extremely expensive to play competitively compared to free rivals,greedy complicated niche,8
Crucible,Hero Shooter,2020,2020,AAA,Free to Play,Design by Committee,Tried to be too many genres at once and mastered none,bland confused sluggish,4
Cyberpunk 2077 (Launch Ver),RPG,2020,N/A,AAA,Upfront Purchase,Performance,Unplayable on last-gen consoles despite promises,broken lying buggy,10
Google Stadia Games,Cloud Platform,2019,2023,AAA,Subscription/Purchase,Infrastructure,Input lag and business model confusion,laggy ownership-issues tech-demo,7
Suicide Squad: KTJL,Looter Shooter,2024,N/A,AAA,Live Service,Tone Deafness,Disrespectful to beloved characters and generic shooting,insulting boring ui-clutter,8
Redfall,Coop Shooter,2023,N/A,AAA,Game Pass + Purchase,Underdevelopment,Extremely weak AI and unfinished mechanics,empty bland embarrassing,9
Halo Infinite (Live Service Failure),FPS,2021,N/A,AAA,Free to Play,Content Drought,Lack of updates and broken progression system,fumbled wasted-potential empty,7
Overwatch 2,Hero Shooter,2022,N/A,AAA,Free to Play,Monetization Shift,P2W perception and cancellation of PvE vision,betrayal greedy downgrade,8
Battlefield 2042,FPS,2021,N/A,AAA,Upfront Purchase,Technical Issues,Huge bugs and missing core Battlefield features,chaotic unfinished corporate,9
Final Fantasy XIV (1.0),MMO,2010,2012,AAA,Subscription,Engine Failure,Broken UI and unplayable combat system,disaster unusable sluggish,9
Fallout 76,Survival Online RPG,2018,N/A,AAA,Upfront + MTX,Broken Launch,"Bugs, lies, and no NPCs at release",empty buggy cash-grab,10
WWE 2K20,Sports Fighting,2019,N/A,AAA,Upfront Purchase,Quality Collapse,Game-breaking bugs and glitchy animations,meme broken embarrassing,10
ReCore,Action Adventure,2016,N/A,AA,Upfront,Content Issues,Repetitive design and unfinished world,empty repetitive mid,5
Skull & Bones,Pirate Adventure,2024,N/A,AAA,Full Price,Direction Changes,Built around shallow live-service loop,repetitive shallow overpriced,7
Roller Champions,Sports Multiplayer,2022,N/A,AA,Free to Play,Player Retention,No content variety and matchmaking issues,fun-but-dead quickly-forgotten,5
Hyper Scape,Battle Royale,2020,2022,AAA,Free to Play,Poor Design Identity,Fast vertical gameplay confused players,overstimulating empty dead,6
Hyperscape,BR,2020,2022,AAA,Free to Play,Poor UX,Hard-to-read visuals and low player retention,confusing fast forgotten,6
Riders Republic,Extreme Sports,2021,N/A,AAA,Live Service,Identity Confusion,Felt too chaotic and unfocused,fun-but-lifeless content-thin,4
The Culling 2,Battle Royale,2018,2018,Indie,Upfront Purchase,Bad Model Change,Removed what fans liked and copied PUBG badly,disaster empty refund-wave,10
Torchlight III,ARPG,2020,N/A,AA,Upfront Purchase,Design Regression,Turned MMO project into downgraded ARPG,watered-down mobile-feel,6
Daikatana,FPS,2000,N/A,AAA,Upfront Purchase,Development Hell,AI bugs and poor level design,overhyped flop bad,10
Duke Nukem Forever,FPS,2011,N/A,AAA,Upfront Purchase,15 Years of Mismanagement,Outdated gameplay and cringe writing,outdated cringe clunky,9
Mass Effect: Andromeda,RPG,2017,N/A,AAA,Upfront Purchase,Animation Issues,Dead facial animations became memes,awkward glitchy disappointing,8
Aliens: Colonial Marines,FPS,2013,N/A,AAA,Upfront Purchase,False Advertising,E3 graphics and AI didn't match final game,fake buggy dumb-AI,9
Brink,Parkour Shooter,2011,N/A,AAA,Upfront Purchase,Overhype,Promise of seamless movement wasn't achieved,mediocre clunky limited,6
Paragon,Hero Shooter MOBA,2016,2018,AAA,Free to Play,Competition,Fortnite cannibalized resources,dead abandoned overshadowed,7
Lawbreakers,Arena Shooter,2017,2018,AA,Upfront Purchase,Competition,Overwatch dominance,forgotten generic skill-gap,5
WildStar,MMO,2014,2018,AAA,Subscription → F2P,Complexity,Endgame too hardcore for general audience,difficult niche burnout,8
Realm Royale,BR Class-based,2018,N/A,AA,Free to Play,Identity Loss,Shifted designs too often,confused inconsistent forgotten,6
Anthem Next (Cancelled),Looter Shooter,Cancelled,2021,AAA,Live Service,Abandonment,EA cancelled full reboot attempt,dead aborted sad,8
"""

# Load data
df = pd.read_csv(StringIO(data_csv))

# 2. DATA CLEANING
# Replace "N/A" strings with real None types (NULL in database) so we can query them properly
df = df.replace('N/A', None)

# 3. CREATE DATABASE CONNECTION
# This creates a file named 'game_failures.db' on your computer
conn = sqlite3.connect('game_failures.db')
cursor = conn.cursor()

# 4. WRITE DATA TO DATABASE
# 'games' is the name of the table we are creating
df.to_sql('games', conn, if_exists='replace', index=False)

print("Database created successfully!\n")

# 5. EXAMPLE ANALYTICS QUERIES

print("--- Query 1: Which genres have the highest average 'Hype vs Reality' gap? ---")
query_hype = """
SELECT Genre, round(avg(Hype_vs_Reality_Gap), 1) as Avg_Hype_Gap 
FROM games 
GROUP BY Genre 
ORDER BY Avg_Hype_Gap DESC 
LIMIT 5
"""
print(pd.read_sql(query_hype, conn))
print("\n")

print("--- Query 2: What are the top reasons AAA games fail? ---")
query_aaa = """
SELECT Primary_Reason, count(*) as Count 
FROM games 
WHERE Budget_Tier = 'AAA' 
GROUP BY Primary_Reason 
ORDER BY Count DESC 
LIMIT 3
"""
print(pd.read_sql(query_aaa, conn))
print("\n")

print("--- Query 3: Find games that shut down the same year they released (Speedrun to Failure) ---")
query_fast_fail = """
SELECT Game_Name, Genre, Year_Released 
FROM games 
WHERE Year_Released = Year_Shutdown
"""
print(pd.read_sql(query_fast_fail, conn))

# Close the connection when done
conn.close()