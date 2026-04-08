import pandas as pd
import numpy as np
from utils.database import Database
from utils.auth import Auth
import random
from datetime import datetime, timedelta

def create_sample_movies():
    """Create sample movie data"""
    movies = [
        {
            'title': 'The Shawshank Redemption',
            'genres': 'Drama',
            'director': 'Frank Darabont',
            'actors': 'Tim Robbins, Morgan Freeman, Bob Gunton',
            'plot': 'Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.',
            'release_year': 1994,
            'poster_url': 'https://placehold.co/300x450/1f4e79/ffffff?text=Shawshank+Redemption',
            'imdb_id': 'tt0111161'
        },
        {
            'title': 'The Godfather',
            'genres': 'Crime, Drama',
            'director': 'Francis Ford Coppola',
            'actors': 'Marlon Brando, Al Pacino, James Caan',
            'plot': 'The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.',
            'release_year': 1972,
            'poster_url': 'https://placehold.co/300x450/8b4513/ffffff?text=The+Godfather',
            'imdb_id': 'tt0068646'
        },
        {
            'title': 'The Dark Knight',
            'genres': 'Action, Crime, Drama',
            'director': 'Christopher Nolan',
            'actors': 'Christian Bale, Heath Ledger, Aaron Eckhart',
            'plot': 'When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests.',
            'release_year': 2008,
            'poster_url': 'https://placehold.co/300x450/000000/ffffff?text=Dark+Knight',
            'imdb_id': 'tt0468569'
        },
        {
            'title': 'Pulp Fiction',
            'genres': 'Crime, Drama',
            'director': 'Quentin Tarantino',
            'actors': 'John Travolta, Uma Thurman, Samuel L. Jackson',
            'plot': 'The lives of two mob hitmen, a boxer, a gangster and his wife intertwine in four tales of violence and redemption.',
            'release_year': 1994,
            'poster_url': 'https://placehold.co/300x450/ff6b35/ffffff?text=Pulp+Fiction',
            'imdb_id': 'tt0110912'
        },
        {
            'title': 'Forrest Gump',
            'genres': 'Drama, Romance',
            'director': 'Robert Zemeckis',
            'actors': 'Tom Hanks, Robin Wright, Gary Sinise',
            'plot': 'The presidencies of Kennedy and Johnson, the Vietnam War, and other historical events unfold from the perspective of an Alabama man.',
            'release_year': 1994,
            'poster_url': 'https://placehold.co/300x450/228b22/ffffff?text=Forrest+Gump',
            'imdb_id': 'tt0109830'
        },
        {
            'title': 'Inception',
            'genres': 'Action, Sci-Fi, Thriller',
            'director': 'Christopher Nolan',
            'actors': 'Leonardo DiCaprio, Marion Cotillard, Tom Hardy',
            'plot': 'A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea.',
            'release_year': 2010,
            'poster_url': 'https://placehold.co/300x450/4169e1/ffffff?text=Inception',
            'imdb_id': 'tt1375666'
        },
        {
            'title': 'The Matrix',
            'genres': 'Action, Sci-Fi',
            'director': 'Lana Wachowski, Lilly Wachowski',
            'actors': 'Keanu Reeves, Laurence Fishburne, Carrie-Anne Moss',
            'plot': 'A computer programmer is led to fight an underground war against powerful computers who have constructed his entire reality.',
            'release_year': 1999,
            'poster_url': 'https://placehold.co/300x450/008000/ffffff?text=The+Matrix',
            'imdb_id': 'tt0133093'
        },
        {
            'title': 'Goodfellas',
            'genres': 'Biography, Crime, Drama',
            'director': 'Martin Scorsese',
            'actors': 'Robert De Niro, Ray Liotta, Joe Pesci',
            'plot': 'The story of Henry Hill and his life in the mob, covering his relationship with his wife Karen Hill and his mob partners.',
            'release_year': 1990,
            'poster_url': 'https://placehold.co/300x450/dc143c/ffffff?text=Goodfellas',
            'imdb_id': 'tt0099685'
        },
        {
            'title': 'The Lord of the Rings: The Return of the King',
            'genres': 'Action, Adventure, Drama',
            'director': 'Peter Jackson',
            'actors': 'Elijah Wood, Viggo Mortensen, Ian McKellen',
            'plot': 'Gandalf and Aragorn lead the World of Men against Saurons army to draw his gaze from Frodo and Sam as they approach Mount Doom.',
            'release_year': 2003,
            'poster_url': 'https://placehold.co/300x450/daa520/ffffff?text=LOTR+Return',
            'imdb_id': 'tt0167260'
        },
        {
            'title': 'Fight Club',
            'genres': 'Drama',
            'director': 'David Fincher',
            'actors': 'Brad Pitt, Edward Norton, Helena Bonham Carter',
            'plot': 'An insomniac office worker and a devil-may-care soap maker form an underground fight club.',
            'release_year': 1999,
            'poster_url': 'https://placehold.co/300x450/800080/ffffff?text=Fight+Club',
            'imdb_id': 'tt0137523'
        },
        {
            'title': 'Star Wars: Episode IV - A New Hope',
            'genres': 'Action, Adventure, Fantasy',
            'director': 'George Lucas',
            'actors': 'Mark Hamill, Harrison Ford, Carrie Fisher',
            'plot': 'Luke Skywalker joins forces with a Jedi Knight, a cocky pilot, a Wookiee and two droids to save the galaxy.',
            'release_year': 1977,
            'poster_url': 'https://placehold.co/300x450/ffd700/000000?text=Star+Wars',
            'imdb_id': 'tt0076759'
        },
        {
            'title': 'The Lord of the Rings: The Fellowship of the Ring',
            'genres': 'Action, Adventure, Drama',
            'director': 'Peter Jackson',
            'actors': 'Elijah Wood, Ian McKellen, Orlando Bloom',
            'plot': 'A meek Hobbit from the Shire and eight companions set out on a journey to destroy the powerful One Ring.',
            'release_year': 2001,
            'poster_url': 'https://placehold.co/300x450/8b4513/ffffff?text=LOTR+Fellowship',
            'imdb_id': 'tt0120737'
        },
        {
            'title': 'Interstellar',
            'genres': 'Adventure, Drama, Sci-Fi',
            'director': 'Christopher Nolan',
            'actors': 'Matthew McConaughey, Anne Hathaway, Jessica Chastain',
            'plot': 'A team of explorers travel through a wormhole in space in an attempt to ensure humanitys survival.',
            'release_year': 2014,
            'poster_url': 'https://placehold.co/300x450/2f4f4f/ffffff?text=Interstellar',
            'imdb_id': 'tt0816692'
        },
        {
            'title': 'The Avengers',
            'genres': 'Action, Adventure, Sci-Fi',
            'director': 'Joss Whedon',
            'actors': 'Robert Downey Jr., Chris Evans, Scarlett Johansson',
            'plot': 'Earths mightiest heroes must come together and learn to fight as a team to stop the mischievous Loki.',
            'release_year': 2012,
            'poster_url': 'https://placehold.co/300x450/ff0000/ffffff?text=Avengers',
            'imdb_id': 'tt0848228'
        },
        {
            'title': 'Titanic',
            'genres': 'Drama, Romance',
            'director': 'James Cameron',
            'actors': 'Leonardo DiCaprio, Kate Winslet, Billy Zane',
            'plot': 'A seventeen-year-old aristocrat falls in love with a kind but poor artist aboard the luxurious, ill-fated R.M.S. Titanic.',
            'release_year': 1997,
            'poster_url': 'https://placehold.co/300x450/4682b4/ffffff?text=Titanic',
            'imdb_id': 'tt0120338'
        },
        {
            'title': 'Oppenheimer',
            'genres': 'Biography, Drama, History',
            'director': 'Christopher Nolan',
            'actors': 'Cillian Murphy, Emily Blunt, Matt Damon',
            'plot': 'The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb during World War II.',
            'release_year': 2023,
            'poster_url': 'https://placehold.co/300x450/1a1a2e/ffffff?text=Oppenheimer',
            'imdb_id': 'tt15398776'
        },
        {
            'title': 'Barbie',
            'genres': 'Adventure, Comedy, Fantasy',
            'director': 'Greta Gerwig',
            'actors': 'Margot Robbie, Ryan Gosling, America Ferrera',
            'plot': 'Barbie and Ken are having the time of their lives in the colorful and seemingly perfect world of Barbie Land, until they begin questioning their existence.',
            'release_year': 2023,
            'poster_url': 'https://placehold.co/300x450/ff69b4/ffffff?text=Barbie',
            'imdb_id': 'tt1517268'
        },
        {
            'title': 'Dune: Part Two',
            'genres': 'Action, Adventure, Drama',
            'director': 'Denis Villeneuve',
            'actors': 'Timothée Chalamet, Zendaya, Rebecca Ferguson',
            'plot': 'Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/c8a96e/000000?text=Dune+Part+Two',
            'imdb_id': 'tt15239678'
        },
        {
            'title': 'Inside Out 2',
            'genres': 'Animation, Adventure, Comedy',
            'director': 'Kelsey Mann',
            'actors': 'Amy Poehler, Maya Hawke, Kensington Tallman',
            'plot': 'Riley enters adolescence and her mind headquarters must make room for new emotions as she faces the challenges of growing up.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/ff8c00/ffffff?text=Inside+Out+2',
            'imdb_id': 'tt22022452'
        },
        {
            'title': 'Deadpool & Wolverine',
            'genres': 'Action, Comedy, Sci-Fi',
            'director': 'Shawn Levy',
            'actors': 'Ryan Reynolds, Hugh Jackman, Emma Corrin',
            'plot': 'Deadpool is recruited by the Time Variance Authority and teams up with a variant Wolverine to save the multiverse.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/cc0000/ffffff?text=Deadpool+Wolverine',
            'imdb_id': 'tt6263850'
        },
        {
            'title': 'Alien: Romulus',
            'genres': 'Horror, Sci-Fi, Thriller',
            'director': 'Fede Álvarez',
            'actors': 'Cailee Spaeny, David Jonsson, Archie Renaux',
            'plot': 'A group of young space colonizers come face to face with the most terrifying life form in the universe while scavenging an abandoned space station.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/0d0d0d/ffffff?text=Alien+Romulus',
            'imdb_id': 'tt18412256'
        },
        {
            'title': 'Wicked',
            'genres': 'Drama, Fantasy, Musical',
            'director': 'Jon M. Chu',
            'actors': 'Cynthia Erivo, Ariana Grande, Jonathan Bailey',
            'plot': 'The untold story of the witches of Oz: Elphaba, a young woman misunderstood because of her unusual green skin, and Glinda, a popular young woman.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/2e8b57/ffffff?text=Wicked',
            'imdb_id': 'tt1262426'
        },
        {
            'title': 'A Complete Unknown',
            'genres': 'Biography, Drama, Music',
            'director': 'James Mangold',
            'actors': 'Timothée Chalamet, Elle Fanning, Monica Barbaro',
            'plot': 'The story of Bob Dylan\'s rise to fame in New York City in the early 1960s.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/2c2c2c/ffffff?text=A+Complete+Unknown',
            'imdb_id': 'tt11563598'
        },
        {
            'title': 'Conclave',
            'genres': 'Drama, Mystery, Thriller',
            'director': 'Edward Berger',
            'actors': 'Ralph Fiennes, Stanley Tucci, John Lithgow',
            'plot': 'A cardinal oversees the secret process of choosing a new Pope and uncovers a shocking secret that could shake the foundations of the Church.',
            'release_year': 2024,
            'poster_url': 'https://placehold.co/300x450/8b0000/ffffff?text=Conclave',
            'imdb_id': 'tt20215234'
        },
        {
            'title': 'Mickey 17',
            'genres': 'Comedy, Drama, Sci-Fi',
            'director': 'Bong Joon-ho',
            'actors': 'Robert Pattinson, Naomi Ackie, Steven Yeun',
            'plot': 'An expendable employee on a human expedition to colonize an ice planet is sent on a suicide mission and replaced by a new clone — but the old one survives.',
            'release_year': 2025,
            'poster_url': 'https://placehold.co/300x450/003366/ffffff?text=Mickey+17',
            'imdb_id': 'tt13560574'
        },
        {
            'title': 'The Accountant 2',
            'genres': 'Action, Crime, Thriller',
            'director': 'Gavin O\'Connor',
            'actors': 'Ben Affleck, Jon Bernthal, J.K. Simmons',
            'plot': 'Christian Wolff teams up with his estranged brother Brax to uncover a deadly conspiracy.',
            'release_year': 2025,
            'poster_url': 'https://placehold.co/300x450/1c1c1c/ffffff?text=Accountant+2',
            'imdb_id': 'tt21692408'
        },
        {
            'title': 'Avatar: Fire and Ash',
            'genres': 'Action, Adventure, Sci-Fi',
            'director': 'James Cameron',
            'actors': 'Sam Worthington, Zoe Saldaña, Sigourney Weaver',
            'plot': 'Jake Sully and Neytiri encounter the aggressive Ash People as conflict spreads further across Pandora.',
            'release_year': 2025,
            'poster_url': 'https://placehold.co/300x450/8b0000/ffffff?text=Avatar+Fire+Ash',
            'imdb_id': 'tt1752299'
        },
        {
            'title': 'Avengers: Doomsday',
            'genres': 'Action, Adventure, Sci-Fi',
            'director': 'Anthony Russo, Joe Russo',
            'actors': 'Robert Downey Jr., Pedro Pascal, Vanessa Kirby',
            'plot': 'The Avengers face their greatest threat yet as they encounter Doctor Doom, putting the fate of the multiverse at stake.',
            'release_year': 2026,
            'poster_url': 'https://placehold.co/300x450/003300/ffffff?text=Avengers+Doomsday',
            'imdb_id': 'tt21262590'
        },
        {
            'title': 'The Batman Part II',
            'genres': 'Action, Crime, Drama',
            'director': 'Matt Reeves',
            'actors': 'Robert Pattinson, Zoë Kravitz, Colin Farrell',
            'plot': 'Bruce Wayne faces a new wave of corruption and terror from Gotham City\'s criminal underworld.',
            'release_year': 2026,
            'poster_url': 'https://placehold.co/300x450/000000/ff0000?text=The+Batman+II',
            'imdb_id': 'tt1877830'
        },
        {
            'title': 'Toy Story 5',
            'genres': 'Animation, Adventure, Comedy',
            'director': 'Andrew Stanton',
            'actors': 'Tom Hanks, Tim Allen',
            'plot': 'Woody, Buzz and the rest of the gang grapple with how toys fit into a world increasingly dominated by electronics and screens.',
            'release_year': 2026,
            'poster_url': 'https://placehold.co/300x450/0066cc/ffffff?text=Toy+Story+5',
            'imdb_id': 'tt26658092'
        },
        {
            'title': 'The Mandalorian & Grogu',
            'genres': 'Action, Adventure, Sci-Fi',
            'director': 'Jon Favreau',
            'actors': 'Pedro Pascal',
            'plot': 'Din Djarin and Grogu embark on a new cinematic journey as they navigate the galaxy far, far away.',
            'release_year': 2026,
            'poster_url': 'https://placehold.co/300x450/b8860b/ffffff?text=Mandalorian+Grogu',
            'imdb_id': 'tt30825316',
            'content_type': 'movie'
        },
        {
            'title': 'Breaking Bad',
            'genres': 'Crime, Drama, Thriller',
            'director': 'Vince Gilligan',
            'actors': 'Bryan Cranston, Aaron Paul, Anna Gunn',
            'plot': 'A chemistry teacher diagnosed with inoperable lung cancer turns to manufacturing and selling methamphetamine.',
            'release_year': 2008,
            'poster_url': '',
            'imdb_id': 'tt0903747',
            'content_type': 'series'
        },
        {
            'title': 'Game of Thrones',
            'genres': 'Action, Adventure, Drama',
            'director': 'David Benioff, D.B. Weiss',
            'actors': 'Emilia Clarke, Peter Dinklage, Kit Harington',
            'plot': 'Nine noble families fight for control over the lands of Westeros, while an ancient enemy returns.',
            'release_year': 2011,
            'poster_url': '',
            'imdb_id': 'tt0944947',
            'content_type': 'series'
        },
        {
            'title': 'Stranger Things',
            'genres': 'Drama, Fantasy, Horror',
            'director': 'The Duffer Brothers',
            'actors': 'Millie Bobby Brown, Finn Wolfhard, Winona Ryder',
            'plot': 'When a young boy vanishes, a small town uncovers a mystery involving secret experiments and terrifying supernatural forces.',
            'release_year': 2016,
            'poster_url': '',
            'imdb_id': 'tt4574334',
            'content_type': 'series'
        },
        {
            'title': 'The Last of Us',
            'genres': 'Action, Drama, Horror',
            'director': 'Craig Mazin, Neil Druckmann',
            'actors': 'Pedro Pascal, Bella Ramsey, Anna Torv',
            'plot': 'After a global pandemic destroys civilization, a hardened survivor takes charge of a 14-year-old girl who may be humanity\'s last hope.',
            'release_year': 2023,
            'poster_url': '',
            'imdb_id': 'tt3581920',
            'content_type': 'series'
        },
        {
            'title': 'Shogun',
            'genres': 'Adventure, Drama, History',
            'director': 'Justin Marks, Rachel Kondo',
            'actors': 'Hiroyuki Sanada, Cosmo Jarvis, Anna Sawai',
            'plot': 'When a mysterious European ship is found marooned in a nearby fishing village, Lord Yoshii Toranaga discovers secrets that could tip the scales of power.',
            'release_year': 2024,
            'poster_url': '',
            'imdb_id': 'tt2788316',
            'content_type': 'series'
        },
        {
            'title': 'Spider-Man: Into the Spider-Verse',
            'genres': 'Animation, Action, Adventure',
            'director': 'Bob Persichetti, Peter Ramsey, Rodney Rothman',
            'actors': 'Shameik Moore, Jake Johnson, Hailee Steinfeld',
            'plot': 'Teen Miles Morales becomes the Spider-Man of his universe, and must join with five spider-powered individuals from other dimensions to stop a threat for all realities.',
            'release_year': 2018,
            'poster_url': '',
            'imdb_id': 'tt4633694',
            'content_type': 'movie'
        },
        {
            'title': 'Spider-Man: Across the Spider-Verse',
            'genres': 'Animation, Action, Adventure',
            'director': 'Joaquim Dos Santos, Kemp Powers, Justin K. Thompson',
            'actors': 'Shameik Moore, Hailee Steinfeld, Brian Tyree Henry',
            'plot': 'Miles Morales catapults across the Multiverse, where he encounters a team of Spider-People charged with protecting its very existence.',
            'release_year': 2023,
            'poster_url': '',
            'imdb_id': 'tt9362722',
            'content_type': 'movie'
        },
        {
            'title': 'Gladiator',
            'genres': 'Action, Adventure, Drama',
            'director': 'Ridley Scott',
            'actors': 'Russell Crowe, Joaquin Phoenix, Connie Nielsen',
            'plot': 'A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.',
            'release_year': 2000,
            'poster_url': '',
            'imdb_id': 'tt0172495',
            'content_type': 'movie'
        },
        {
            'title': 'Gladiator II',
            'genres': 'Action, Adventure, Drama',
            'director': 'Ridley Scott',
            'actors': 'Paul Mescal, Denzel Washington, Pedro Pascal',
            'plot': 'After his home is conquered by the tyrannical emperors who now lead Rome, Lucius is forced to enter the Colosseum and must look to his past to find strength to return the glory of Rome to its people.',
            'release_year': 2024,
            'poster_url': '',
            'imdb_id': 'tt9218128',
            'content_type': 'movie'
        },
        {
            'title': 'No Country for Old Men',
            'genres': 'Crime, Drama, Thriller',
            'director': 'Ethan Coen, Joel Coen',
            'actors': 'Tommy Lee Jones, Javier Bardem, Josh Brolin',
            'plot': 'Violence and mayhem ensue after a hunter stumbles upon a drug deal gone wrong and more than two million dollars in cash near the Rio Grande.',
            'release_year': 2007,
            'poster_url': '',
            'imdb_id': 'tt0477348',
            'content_type': 'movie'
        },
        {
            'title': 'The Silence of the Lambs',
            'genres': 'Crime, Drama, Thriller',
            'director': 'Jonathan Demme',
            'actors': 'Jodie Foster, Anthony Hopkins, Lawrence A. Bonney',
            'plot': 'A young F.B.I. cadet must receive the help of an incarcerated and manipulative cannibal killer to help catch another serial killer, a madman who skins his victims.',
            'release_year': 1991,
            'poster_url': '',
            'imdb_id': 'tt0102926',
            'content_type': 'movie'
        },
        {
            'title': 'Se7en',
            'genres': 'Crime, Drama, Mystery',
            'director': 'David Fincher',
            'actors': 'Morgan Freeman, Brad Pitt, Kevin Spacey',
            'plot': 'Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives.',
            'release_year': 1995,
            'poster_url': '',
            'imdb_id': 'tt0114369',
            'content_type': 'movie'
        },
        {
            'title': 'Parasite',
            'genres': 'Drama, Thriller',
            'director': 'Bong Joon Ho',
            'actors': 'Song Kang-ho, Lee Sun-kyun, Cho Yeo-jeong',
            'plot': 'Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.',
            'release_year': 2019,
            'poster_url': '',
            'imdb_id': 'tt6751668',
            'content_type': 'movie'
        },
        {
            'title': 'Everything Everywhere All at Once',
            'genres': 'Action, Adventure, Comedy',
            'director': 'Daniel Kwan, Daniel Scheinert',
            'actors': 'Michelle Yeoh, Stephanie Hsu, Ke Huy Quan',
            'plot': 'A middle-aged Chinese immigrant is swept up into an insane adventure in which she alone can save existence by exploring other universes and connecting with the lives she could have led.',
            'release_year': 2022,
            'poster_url': '',
            'imdb_id': 'tt6701222',
            'content_type': 'movie'
        },
        {
            'title': 'Top Gun: Maverick',
            'genres': 'Action, Drama',
            'director': 'Joseph Kosinski',
            'actors': 'Tom Cruise, Jennifer Connelly, Miles Teller',
            'plot': 'After thirty years, Maverick is still pushing the envelope as a top naval aviator, but must confront ghosts of his past when he leads TOP GUN\'s elite graduates on a mission.',
            'release_year': 2022,
            'poster_url': '',
            'imdb_id': 'tt1745960',
            'content_type': 'movie'
        },
        {
            'title': 'The Sopranos',
            'genres': 'Crime, Drama',
            'director': 'David Chase',
            'actors': 'James Gandolfini, Lorraine Bracco, Edie Falco',
            'plot': 'New Jersey mob boss Tony Soprano deals with personal and professional issues in his home and business life that affect his mental state, leading him to seek professional psychiatric counseling.',
            'release_year': 1999,
            'poster_url': '',
            'imdb_id': 'tt0141842',
            'content_type': 'series'
        },
        {
            'title': 'The Wire',
            'genres': 'Crime, Drama, Thriller',
            'director': 'David Simon',
            'actors': 'Dominic West, Lance Reddick, Sonja Sohn',
            'plot': 'The Baltimore drug scene, as seen through the eyes of drug dealers and law enforcement.',
            'release_year': 2002,
            'poster_url': '',
            'imdb_id': 'tt0306414',
            'content_type': 'series'
        },
        {
            'title': 'Better Call Saul',
            'genres': 'Crime, Drama',
            'director': 'Vince Gilligan, Peter Gould',
            'actors': 'Bob Odenkirk, Rhea Seehorn, Jonathan Banks',
            'plot': 'The trials and tribulations of criminal lawyer Jimmy McGill in the years leading up to his fateful run-in with Walter White and Jesse Pinkman.',
            'release_year': 2015,
            'poster_url': '',
            'imdb_id': 'tt3032476',
            'content_type': 'series'
        },
        {
            'title': 'Succession',
            'genres': 'Comedy, Drama',
            'director': 'Jesse Armstrong',
            'actors': 'Nicholas Braun, Brian Cox, Kieran Culkin',
            'plot': 'The Roy family is known for controlling the biggest media and entertainment company in the world. However, their world changes when their father steps down from the company.',
            'release_year': 2018,
            'poster_url': '',
            'imdb_id': 'tt7660850',
            'content_type': 'series'
        },
        {
            'title': 'The Office',
            'genres': 'Comedy',
            'director': 'Greg Daniels, Ricky Gervais, Stephen Merchant',
            'actors': 'Steve Carell, Jenna Fischer, John Krasinski',
            'plot': 'A mockumentary on a group of typical office workers, where the workday consists of ego clashes, inappropriate behavior, and tedium.',
            'release_year': 2005,
            'poster_url': '',
            'imdb_id': 'tt0386676',
            'content_type': 'series'
        },
        {
            'title': 'Parks and Recreation',
            'genres': 'Comedy',
            'director': 'Greg Daniels, Michael Schur',
            'actors': 'Amy Poehler, Jim O\'Heir, Nick Offerman',
            'plot': 'The absurd antics of an Indiana town\'s public officials as they pursue sundry projects to make their city a better place.',
            'release_year': 2009,
            'poster_url': '',
            'imdb_id': 'tt1266020',
            'content_type': 'series'
        },
        {
            'title': 'True Detective',
            'genres': 'Crime, Drama, Mystery',
            'director': 'Nic Pizzolatto',
            'actors': 'Vince Vaughn, Colin Farrell, Rachel McAdams',
            'plot': 'Seasonal anthology series in which police investigations unearth the personal and professional secrets of those involved, both within and outside the law.',
            'release_year': 2014,
            'poster_url': '',
            'imdb_id': 'tt2356777',
            'content_type': 'series'
        },
        {
            'title': 'Black Mirror',
            'genres': 'Drama, Mystery, Sci-Fi',
            'director': 'Charlie Brooker',
            'actors': 'Daniel Lapaine, Hannah John-Kamen, Michaela Coel',
            'plot': 'An anthology series exploring a twisted, high-tech multiverse where humanity\'s greatest innovations and darkest instincts collide.',
            'release_year': 2011,
            'poster_url': '',
            'imdb_id': 'tt2085059',
            'content_type': 'series'
        },
        {
            'title': 'Peaky Blinders',
            'genres': 'Crime, Drama',
            'director': 'Steven Knight',
            'actors': 'Cillian Murphy, Paul Anderson, Sophie Rundle',
            'plot': 'A gangster family epic set in 1900s England, centering on a gang who sew razor blades in the peaks of their caps, and their fierce boss Tommy Shelby.',
            'release_year': 2013,
            'poster_url': '',
            'imdb_id': 'tt2442560',
            'content_type': 'series'
        },
        {
            'title': 'The Boys',
            'genres': 'Action, Comedy, Crime',
            'director': 'Eric Kripke',
            'actors': 'Karl Urban, Jack Quaid, Antony Starr',
            'plot': 'A group of vigilantes set out to take down corrupt superheroes who abuse their superpowers.',
            'release_year': 2019,
            'poster_url': '',
            'imdb_id': 'tt1190634',
            'content_type': 'series'
        }
    ]
    return movies

def create_sample_users():
    """Create sample users"""
    users = [
        {'username': 'john_doe', 'email': 'john@example.com', 'password': 'password123'},
        {'username': 'jane_smith', 'email': 'jane@example.com', 'password': 'password123'},
        {'username': 'movie_lover', 'email': 'lover@example.com', 'password': 'password123'},
        {'username': 'film_critic', 'email': 'critic@example.com', 'password': 'password123'},
        {'username': 'cinema_fan', 'email': 'fan@example.com', 'password': 'password123'}
    ]
    return users

def populate_database():
    """Populate database with sample data"""
    print("Initializing database...")
    db = Database()
    auth = Auth()
    
    # Add sample movies
    print("Adding sample movies...")
    movies = create_sample_movies()
    movie_ids = []
    
    for movie in movies:
        movie_id = db.add_movie(**movie)
        movie_ids.append(movie_id)
        print(f"Added movie: {movie['title']}")
    
    # Add sample users
    print("Adding sample users...")
    users = create_sample_users()
    user_ids = []
    
    for user in users:
        success, message = auth.register_user(user['username'], user['email'], user['password'])
        if success:
            user_data = db.get_user(user['username'])
            user_ids.append(user_data['id'])
            print(f"Added user: {user['username']}")
        else:
            print(f"Failed to add user {user['username']}: {message}")
    
    # Generate random ratings
    print("Generating sample ratings...")
    for user_id in user_ids:
        # Each user rates 8-12 random movies
        num_ratings = random.randint(8, 12)
        rated_movies = random.sample(movie_ids, num_ratings)
        
        for movie_id in rated_movies:
            # Generate realistic ratings (more 3-5 stars than 1-2)
            rating = random.choices([1, 2, 3, 4, 5], weights=[5, 10, 25, 35, 25])[0]
            db.add_rating(user_id, movie_id, rating)
        
        print(f"Added {num_ratings} ratings for user {user_id}")
    
    # Add some movies to watchlists
    print("Adding movies to watchlists...")
    for user_id in user_ids:
        # Each user adds 2-5 movies to watchlist
        num_watchlist = random.randint(2, 5)
        watchlist_movies = random.sample(movie_ids, num_watchlist)
        
        for movie_id in watchlist_movies:
            db.add_to_watchlist(user_id, movie_id)
        
        print(f"Added {num_watchlist} movies to watchlist for user {user_id}")
    
    print("Database populated successfully!")
    print(f"Added {len(movies)} movies and {len(users)} users")
    print("Sample login credentials:")
    for user in users:
        print(f"  Username: {user['username']}, Password: {user['password']}")

if __name__ == "__main__":
    populate_database()
