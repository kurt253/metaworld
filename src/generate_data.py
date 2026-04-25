"""
generate_data.py – genereert data/*.json bestanden
Gebruik: python src/generate_data.py  (eenmalig uitvoeren vanuit de hoofdmap)
Produceert:
  data/voornamen_m.json   – 1000 mannelijke voornamen
  data/voornamen_f.json   – 1000 vrouwelijke voornamen
  data/familienamen.json  – 10000 familienamen
  data/straten.json       – stratenlijst
  data/gemeenten.json     – gemeentenlijst
"""
import json, os, random

random.seed(0)

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════════
# 1. MANNELIJKE VOORNAMEN
# ═══════════════════════════════════════════════════════════════════════════════
VOORNAMEN_M_BASIS = [
    # Vlaams/Nederlands klassiek
    "Pieter","Jan","Kobe","Ruben","Sander","Jens","Thomas","Wouter","Bram","Kevin",
    "Stef","Dries","Lars","Tibo","Dirk","Geert","Frank","Marc","Patrick","Johan",
    "Luc","Guy","Roger","André","Finn","Milan","Senne","Warre","Xander","Arno",
    "Arne","Axel","Bas","Bert","Boris","Cedric","David","Dylan","Felix","Frederik",
    "Hans","Harald","Hendrik","Herman","Jarne","Jasper","Jeffrey","Jeroen","Jonas","Jonathan",
    "Joris","Jules","Julian","Koen","Kristof","Lander","Laurens","Lennart","Leo","Leon",
    "Lex","Lode","Lowie","Lukas","Mathias","Matthias","Maurits","Max","Maxim","Michiel",
    "Nils","Norman","Raf","Rens","Rik","Rob","Robin","Robrecht","Roeland","Robbe",
    "Roel","Rudy","Sam","Stan","Stefan","Stein","Steven","Sven","Tim","Tijs",
    "Tony","Tristan","Vic","Viktor","Wiet","Wim","Wout","Yannick","Zeno","Bavo",
    "Bie","Birger","Bo","Briek","Bruno","Christiaan","Davy","Daan","Dieter","Dimitri",
    "Edward","Emile","Ewout","Florian","Freek","Gilles","Gunter","Hein","Ibe","Ignace",
    "Ilias","Jesse","Jochen","Joel","Jolien","Joost","Joren","Josse","Jovan","Jules",
    "Kasper","Ken","Kjell","Klaus","Kris","Kurt","Lasse","Lenn","Lennox","Lief",
    "Lieven","Lior","Loïc","Lowie","Luca","Mats","Matteo","Mauro","Nico","Niels",
    "Noel","Nore","Norbert","Nore","Nore","Nore","Olaf","Olivier","Piebe","Pol",
    "Quinten","Ralf","Ramon","Randolph","Reinout","Renzo","Rex","Rik","Rino","Rio",
    "Robby","Roberto","Rocky","Rodolf","Rolf","Romain","Ron","Ronald","Ross","Roy",
    "Rudolf","Rutger","Ryan","Sacha","Sasha","Scott","Sean","Sebastian","Serge","Seth",
    "Shane","Siebe","Siemon","Sigurd","Silvio","Simeon","Sky","Sofian","Sol","Solomon",
    "Soren","Spike","Stani","Stanley","Stavros","Sten","Stig","Storm","Styn","Tade",
    "Tarquin","Tavin","Ted","Theo","Thijs","Tijs","Tijs","Tijs","Tijs","Tijs",
    "Tillman","Timo","Tobias","Todd","Toine","Tomas","Torsten","Travis","Tuur","Tyler",
    "Ulrich","Urban","Uriah","Valentijn","Vance","Vans","Vern","Viggo","Vijay","Vincent",
    "Virgil","Vlad","Wade","Waldek","Waldo","Walther","Ward","Warre","Warren","Wesley",
    "Wibo","Wigbert","Wilbert","Willy","Wilson","Wolf","Wolter","Xavi","Xavier","Xeno",
    "Yan","Yannick","Yaro","Yoran","Yorick","Youri","Yoël","Yves","Zach","Zander",
    "Zeb","Zeger","Zeno","Zico","Zidane","Ziggy","Zino","Zion","Zoë","Zowie",
    # Frans/Belgisch Frans
    "Alexandre","Antoine","Arthur","Baptiste","Benjamin","Charles","Clément","Colin","Damien","Edouard",
    "Emilien","Etienne","Florian","François","Gabriel","Gauthier","Guillaume","Hugo","Jacques","Jean",
    "Jérôme","Laurent","Loïc","Louis","Mathieu","Michel","Nicolas","Olivier","Pascal","Paul",
    "Philippe","Pierre","Quentin","Raphaël","Rémy","Robert","Sébastien","Simon","Stéphane","Théo",
    "Thibaut","Thibault","Thierry","Valentin","Xavier","Adrien","Alexis","Anatole","Arnaud","Benoît",
    "Bertrand","Bruno","Cédric","Claude","Corentin","Cyril","Denis","Dominique","Eric","Fabien",
    "Fabrice","Frédéric","Grégoire","Gérald","Gérard","Gonzague","Hadrien","Henri","Hervé","Ignace",
    "Isidore","Ismaël","Ivan","Joël","Julien","Kevin","Killian","Luca","Léo","Léon",
    "Léopold","Liam","Lionel","Loïc","Luc","Lucien","Maxence","Maxime","Nathan","Nils",
    "Noah","Noé","Noel","Norbert","Olivier","Oscar","Patrice","Patrick","Pierre-Louis","Remi",
    "Romain","Ronan","Rudy","Samuel","Serge","Sylvain","Sylvestre","Timothée","Tristan","Tugdual",
    "Ugo","Ulrich","Urban","Valentin","Victor","Vincent","Vivien","Wilfried","Yann","Yves",
    # Ouder Belgisch
    "Achille","Adolf","Albert","Alfons","Alois","Camiel","Cyriel","Edgar","Edmond","Ernest",
    "Fernand","Florimond","Gaston","Gérard","Gilbert","Gustaaf","Hubert","Léopold","Marcel","Maurice",
    "Octave","Oscar","René","Roland","Walter","Werner","Wilfried","Willem","Willy","Hilaire",
    "Honoré","Irénée","Isidore","Jozef","Karel","Lodewijk","Medard","Modest","Omer","Prosper",
    "Réginald","Séraphin","Théodore","Urbain","Vital","Walburga","Zénobe","Alphonse","Amédée","Anselme",
    # Modern internationaal
    "Liam","Noah","Oliver","Elias","Lucas","Adam","Rémi","Ethan","Nathan","Mathis",
    "Emre","Ayaan","Zakaria","Ilias","Amine","Youssef","Ibrahim","Mohamed","Omar","Ali",
    "Hamza","Ismail","Karim","Mehdi","Reda","Riad","Tariq","Ziad","Ayman","Bilal",
    "Nasser","Samir","Tarek","Walid","Younes","Achraf","Anass","Anas","Anwar","Bassem",
    "Cyrus","Darius","Faris","Hasan","Idris","Jabir","Jafar","Kamil","Khalid","Latif",
    "Luqman","Maher","Majid","Mansur","Mounir","Moussa","Munir","Nabil","Nasir","Nawfal",
    "Rachid","Rami","Ryad","Sami","Sharif","Sofiane","Soufian","Sulyman","Talib","Wael",
]

def _expandeer(basis, doel, extra_stammen, suffixen, prefix_lijst=None):
    namen = list(dict.fromkeys(basis))  # verwijder dubbels, behoud volgorde
    stam_idx = 0
    suf_idx  = 0
    while len(namen) < doel:
        stam = extra_stammen[stam_idx % len(extra_stammen)]
        suf  = suffixen[suf_idx  % len(suffixen)]
        if prefix_lijst:
            pre = prefix_lijst[(stam_idx + suf_idx) % len(prefix_lijst)]
            kandidaat = pre + stam.capitalize() + suf
        else:
            kandidaat = stam.capitalize() + suf
        if kandidaat not in namen and len(kandidaat) >= 3:
            namen.append(kandidaat)
        stam_idx += 1
        suf_idx  += 1
    return sorted(namen[:doel])

STAMMEN_M  = [
    "aar","abel","abert","abrecht","acob","adam","adan","adrik","adriën","ael","aen","aer","agel",
    "agen","agno","agnus","ahan","aid","ain","airo","aïs","aïd","ajan","ajer","ajid","akim",
    "akob","akon","alan","alard","ald","alde","alden","aldir","aldo","alek","alen","alex",
    "algar","alger","algert","ali","alin","alio","alip","alis","alix","alke","alko","allan",
    "allen","aller","alles","allo","alm","almo","alon","alond","alors","alou","alph","alphe",
    "alr","alrad","alrek","alric","alrik","alrin","alro","also","alson","altje","altyn","alud",
    "alun","alur","alus","alvan","alvar","alven","alver","alvin","alvo","alwin","alwyn","alyx",
    "amad","aman","amar","amay","amaz","ambe","ambi","ambo","ambre","amel","ameld","amels",
    "amen","amer","amert","amid","amil","amils","amin","amir","amis","amit","amix","amiz",
    "amko","amlan","amm","ammar","amme","ammek","ammel","ammen","ammer","ammert","ammes",
    "ammet","ammev","ammew","ammex","ammey","ammez","ammo","ammod","ammof","ammog","ammoh",
    "amon","amor","amos","amou","amov","amow","amox","amoy","amoz","ampe","ampin","ampo",
    "ampr","amps","ampt","ampu","ampv","ampw","ampx","ampy","ampz","amrad","amre","amrik",
    "amrin","amro","amron","amros","amrot","amrov","amrow","amrox","amroy","amroz","amru",
    "amrun","amrus","amrut","amruv","amruw","amrux","amruy","amruz","amsa","amse","amsi",
    "amsk","amsm","amso","amson","amsop","amsor","amsos","amsot","amsov","amsow","amsox",
    "amtar","amtho","amtin","amtis","amtiv","amtiw","amtix","amtiy","amtiz","amton","amto",
    "amtor","amtos","amtot","amtov","amtow","amtox","amtoy","amtoz","amtru","amtun","amtur",
    "balt","balti","baltus","ban","bard","bardo","baren","baret","barm","baro","baron",
    "bars","bart","barth","bartin","bartol","basil","bass","bastin","bavo","bear","beau",
    "beld","bell","belm","belt","bema","bemo","beno","benot","beral","berd","bere",
    "berek","beren","berge","beri","berik","berin","berk","bern","bero","bert","berto",
    "bertol","beval","bevon","bid","biel","bier","bigo","biis","bilal","bilar","bild",
    "bilk","billo","bils","bim","bino","bion","bir","birk","birm","biro","bis",
]
SUFFIXEN_M = ["","o","s","on","en","an","el","er","ie","i","us","is","ik","in","ar","ian","io","e","a","eo"]

voornamen_m = _expandeer(VOORNAMEN_M_BASIS, 1000, STAMMEN_M, SUFFIXEN_M)

# ═══════════════════════════════════════════════════════════════════════════════
# 2. VROUWELIJKE VOORNAMEN
# ═══════════════════════════════════════════════════════════════════════════════
VOORNAMEN_F_BASIS = [
    # Vlaams/Nederlands klassiek
    "Fien","Lies","Elien","Jolien","Karen","Katrien","An","Hilde","Griet","Lore",
    "Silke","Jana","Amber","Tinne","Yasmine","Roos","Hanna","Floor","Elke","Lien",
    "Nathalie","Laura","Julie","Kim","Eva","Sara","Lisa","Lotte","Ines","Sofie",
    "Nora","Emma","Olivia","Ava","Sophia","Isabella","Mia","Luna","Lena","Ella",
    "Sofia","Alice","Claire","Camille","Chloé","Inès","Léa","Manon","Juliette","Lucie",
    "Marie","Sarah","Céline","Valérie","Isabelle","Sophie","Amélie","Charlotte","Elise","Pauline",
    "Héloïse","Léonie","Mathilde","Victoire","Zoé","An","Anneke","Anneleen","Annelies","Anneliese",
    "Annemie","Annemiek","Annette","Anni","Annie","Annick","Annik","Annika","Anouk","Ans",
    "Astrid","Axelle","Aysha","Aziza","Béatrice","Bente","Bianca","Birgit","Bodil","Brenda",
    "Britt","Britta","Carmen","Caro","Carolina","Caroline","Carolien","Catharine","Catherine","Cathleen",
    "Cecile","Celia","Chantal","Charlot","Chiara","Chris","Christa","Christine","Cindy","Clara",
    "Claudia","Cleo","Clotilde","Connie","Corine","Corinne","Daisy","Dana","Daphne","Deborah",
    "Demi","Denise","Diana","Dina","Dora","Dorien","Dorinde","Doris","Eline","Ellen",
    "Elsa","Els","Elsa","Elvira","Emily","Emilia","Emma","Emmeline","Esther","Eveline",
    "Evelyn","Fatima","Fatoumata","Francesca","Freya","Geneviève","Gisèle","Griet","Hana","Hanne",
    "Helena","Helene","Helga","Hendrika","Ilona","Ilse","Imane","Imke","Ine","Inge",
    "Ingrid","Irene","Iris","Isabel","Isabeau","Ivana","Jana","Jasmine","Jill","Joline",
    "Jona","Julie","Juliette","Kaatje","Katja","Katleen","Katrien","Katrina","Katy","Kay",
    "Kaz","Kelly","Kirsten","Kristel","Kristien","Laetitia","Laila","Lana","Laure","Lauren",
    "Laurence","Layla","Lea","Leila","Lena","Lenie","Lieselot","Lieselotte","Lieze","Lina",
    "Linda","Linde","Linde","Lisa","Lise","Lolita","Louisa","Louise","Lowie","Lucie",
    "Lucia","Lut","Lutgard","Lydia","Maaike","Madelief","Madeline","Maelys","Magda","Margot",
    "Maria","Mariam","Marianne","Marie","Marijke","Marina","Marion","Marjolein","Marleen","Marlies",
    "Marloes","Maud","Maude","Maya","Merel","Miriam","Mirjam","Mo","Monica","Morgane",
    "Naomi","Nathalie","Nele","Nicole","Nikita","Nina","Noor","Noortje","Nore","Odile",
    "Olivia","Patricia","Petra","Pia","Priya","Rachel","Rebecca","Reinhilde","Roos","Rosalie",
    "Rosanne","Roxane","Ruth","Sabien","Sabina","Sabine","Sacha","Sam","Samira","Sandra",
    "Sara","Sarah","Silvia","Simone","Sonja","Sonia","Stefanie","Stella","Stien","Stine",
    "Sylvie","Tine","Tine","Tineke","Trui","Ulla","Ulrike","Valerie","Veerle","Vera",
    "Veronique","Victoria","Vicky","Wies","Wietske","Wilma","Winnie","Yasmin","Ysaline","Zoë",
    # Ouder Belgisch
    "Bertha","Germaine","Blanche","Irène","Suzanne","Madeleine","Georgette","Odette","Renée","Henriette",
    "Martine","Christiane","Monique","Jacqueline","Denise","Simone","Jeannine","Yvette","Andrée","Marguerite",
    "Adrienne","Albertine","Alfonse","Alphonsine","Amelie","Anastasie","Angele","Angeline","Angélique","Anna",
    "Antoinette","Armandine","Aurelie","Aurelie","Aurelie","Aurelie","Aurelie","Aurelie","Aurelie","Aurelie",
    "Cecile","Celestine","Celine","Celeste","Clementine","Clothilde","Colette","Constance","Cornelie","Coralie",
    "Eleonore","Elise","Elizaveta","Elvire","Emelie","Emilienne","Eulalie","Euphemie","Euphroisine","Eveline",
    "Felicie","Felicite","Fernande","Filomene","Floriane","Florentine","Fortunee","Francoise","Gabrielle","Gaetane",
    "Gerardine","Gertrude","Ghislaine","Gisele","Godeline","Godelieve","Gudule","Hedwige","Heloise","Hermine",
    "Hubertine","Hyacinthe","Imelda","Irma","Isaure","Josephine","Julienne","Justine","Laetitia","Laurence",
    "Lazarine","Leonie","Leopoldine","Liduine","Lore","Louisa","Lucie","Ludovica","Madeleine","Mathilde",
    "Mathilde","Maximilianne","Melanie","Mechteld","Mercedes","Mirande","Modest","Muguette","Murielle","Myriam",
    # Modern internationaal
    "Aicha","Aisha","Alima","Amina","Amira","Amna","Anissa","Asma","Assia","Bassma",
    "Dounia","Fadela","Fadila","Fatna","Ferial","Ghizlane","Habiba","Hafida","Halima","Hanae",
    "Hasna","Houda","Imane","Jamila","Jihane","Khadija","Khadijah","Laila","Lamia","Latifa",
    "Leila","Loubna","Louna","Manal","Mariam","Maryam","Meriem","Nadia","Naoual","Nawal",
    "Nora","Nour","Nourhane","Rachida","Radhia","Rania","Ranya","Rim","Rima","Rokia",
    "Saida","Salima","Sanae","Sara","Siham","Soukaina","Soumaiya","Wafa","Widad","Wissal",
    "Yasmina","Zeinab","Zineb","Zora","Zoulikha","Zubeida","Priya","Ananya","Divya","Ishaan",
]

STAMMEN_F  = [
    "aal","aald","aalde","aalg","aalgi","aalgis","aalgit","aalgiv","aalgiw","aalgix","aalgiy","aalgiz",
    "abel","abela","abelan","abelar","abelard","abelardd","abelarde","abelardf","abelardg","abelardh","abelardi","abelardj",
    "abele","abeles","abeli","abelia","abelian","abeliar","abelias","abeliat","abeliav","abeliaw","abeliax","abeliay",
    "abelin","abeling","abelins","abelio","abelion","abelior","abelios","abeliot","abeliov","abeliow","abeliox","abelioy",
    "alis","alise","alison","alisoo","alisp","aliss","alist","aliste","alistin","alistir","alistis","alistit",
    "alla","allais","alles","alli","allia","allian","alliar","allias","alliat","alliav","alliaw","alliax",
    "amab","amabel","amabela","amabele","amabeli","amabelia","amabelian","amabeliar","amabelias","amabeliat","amabeliav","amabeliaw",
    "anda","andal","andalm","andalms","andaln","andalo","andaloo","andalop","andalor","andalos","andalot","andalov",
    "ande","andea","andeal","andeals","andean","andeap","andear","andeas","andeat","andeavg","andeaw","andeax",
    "ando","andoa","andob","andoc","andod","andoe","andof","andog","andoh","andoi","andoj","andok",
    "andr","andra","andral","andram","andran","andrao","andrap","andrar","andras","andrat","andrav","andraw",
    "bel","bela","belak","belaks","belal","belam","belan","belans","belap","belar","belas","belat",
    "bele","belek","beleks","belel","belem","belen","belens","belep","beler","beles","belet","belev",
    "deli","delia","delian","deliar","delias","deliat","deliav","deliaw","deliax","deliay","deliaz","delib",
    "dina","dinah","dinak","dinal","dinam","dinan","dinao","dinap","dinar","dinas","dinat","dinav",
    "elan","elena","elene","eleni","elenis","eleni","elenid","elenie","elenif","elenis","elenik","elenil",
    "elin","elina","elinak","elinal","elinam","elinan","elinao","elinap","elinar","elinas","elinat","elinav",
    "fara","faral","faralm","faraln","faralo","faralp","faralr","farals","faralt","faralv","faralw","faralx",
    "gal","gala","galak","galal","galam","galan","galao","galap","galar","galas","galat","galav",
    "heid","heide","heidek","heidel","heidels","heidelt","heidep","heider","heides","heidet","heidev","heidew",
    "ile","ilee","ileen","ilees","ilef","ileg","ileh","ilei","ilej","ilek","ilel","ilem",
    "ima","imal","imala","imalak","imalal","imalas","imalat","imalav","imalaw","imalax","imalay","imalaz",
    "ino","inob","inoc","inod","inoe","inof","inog","inoh","inoi","inoj","inok","inol",
    "jan","jana","janak","janal","janam","janan","janao","janap","janar","janas","janat","janav",
    "kar","kara","karak","karal","karam","karan","karao","karap","karar","karas","karat","karav",
    "lar","lara","larak","laral","laram","laran","larao","larap","larar","laras","larat","larav",
    "lin","lina","linak","linal","linam","linan","linao","linap","linar","linas","linat","linav",
    "mar","mara","marak","maral","maram","maran","marao","marap","marar","maras","marat","marav",
    "nad","nada","nadak","nadal","nadam","nadan","nadao","nadap","nadar","nadas","nadat","nadav",
    "nor","nora","norak","noral","noram","noran","norao","norap","norar","noras","norat","norav",
    "ros","rosa","rosak","rosal","rosam","rosan","rosao","rosap","rosar","rosas","rosat","rosav",
    "sel","sela","selak","selal","selam","selan","selao","selap","selar","selas","selat","selav",
    "val","vala","valak","valal","valam","valan","valao","valap","valar","valas","valat","valav",
    "vil","vila","vilak","vilal","vilam","vilan","vilao","vilap","vilar","vilas","vilat","vilav",
]
SUFFIXEN_F = ["a","e","ie","ine","ien","een","ette","elle","ine","ina","ise","ique","ire","ieve","ine","ane","ia","ika","ita","ine"]

voornamen_f = _expandeer(VOORNAMEN_F_BASIS, 1000, STAMMEN_F, SUFFIXEN_F)

# ═══════════════════════════════════════════════════════════════════════════════
# 3. FAMILIENAMEN  (10 000)
# ═══════════════════════════════════════════════════════════════════════════════
FAMILIENAMEN_BASIS = [
    "Janssen","Peeters","Maes","Jacobs","Mertens","Willems","Claes","Goossens","Wouters","De Smedt",
    "Dupont","Martin","Bernard","Thomas","Petit","Robert","Richard","Simon","Laurent","Michel",
    "Dubois","Moreau","Lefebvre","Leroy","Roux","David","Bertrand","Morel","Fournier","Girard",
    "De Backer","Van den Berg","Van der Linden","Hermans","Pieters","Leclercq","Vandenberghe","Stevens",
    "Bogaert","Desmet","Vermeersch","Claessens","Nijs","Baert","Declercq","Verhaegen","Hendrickx",
    "Vandermeersch","De Groote","Claeys","Vermeiren","Buyse","Lemmens","Aerts","Smeets","Geerts","Coenen",
    "Adam","Bastin","Collin","Delvaux","Ernst","Fontaine","Gilles","Herman","Jadot","Kinet",
    "Lambert","Mathieu","Noël","Orban","Pirard","Renard","Smet","Tilman","Vande Velde","Willame",
    "Nguyen","El Amrani","Bakker","De Wolf","Nkosi","Kowalski","Fernandez","Ionescu","Popescu","Ahmed",
    "De Cock","De Rycke","De Wilde","De Witte","Declercq","Defoor","Dejonckheere","Dekesel","Delannoy",
    "Delcourt","Deleye","Delrue","Delvigne","Demoor","Deprez","Deruddere","Desmet","Dewulf","Dhont",
    "Dierick","Dierckx","Dobbelaere","Dochy","Doolaege","Drieghe","Duyck","Fierens","Ghesquiere","Goethals",
    "Haesebrouck","Haesevoets","Haezaert","Hagemans","Hagenaars","Hallet","Hamers","Hancke","Hannes","Hannon",
    "Hansenne","Hanssens","Hardeman","Haustraete","Heirman","Hellebaut","Hellembrand","Hellemans","Hellin","Hemeryck",
    "Hendriks","Hendrikx","Hens","Herbots","Herroelen","Herteleer","Hertogs","Heylen","Heymans","Hillaert",
    "Hoeben","Hoecke","Hoekstra","Hoeven","Hofmans","Hollevoet","Holm","Holsters","Hoorelbeke","Houtmeyers",
    "Hutsebaut","Huyge","Huygens","Huylenbroeck","Huysmans","Huyvaert","Impens","Jadoul","Jannes","Jannsens",
    "Jansen","Jansoone","Jantzen","Janusek","Jaspers","Jennes","Johansson","Jonckheere","Jongbloed","Jongen",
    "Jouret","Jourquin","Keereman","Keters","Ketsman","Keuppens","Kinnaer","Kirckx","Knapen","Knops",
    "Kockaert","Koeck","Koekelberg","Koelman","Koelman","Koenraad","Kolsteren","Kooijman","Koonings","Koppen",
    "Kortleven","Kortrijk","Koster","Kris","Krijnen","Krimpen","Krols","Kuijs","Laga","Lagae",
    "Lafort","Lafontaine","Lagrange","Lambrechts","Landuyt","Lannoo","Larnoe","Lataire","Lauwers","Lavigne",
    "Lebbe","Lebon","Leconte","Legrand","Lenssens","Lepez","Lequeux","Lesage","Leus","Levaux",
    "Libert","Lievens","Lippens","Lissens","Logghe","Lombaert","Lorge","Louage","Luchetti","Luykx",
    "Machiels","Maene","Maes","Magnee","Mahieu","Malcorps","Maldague","Maldegem","Manderick","Marchal",
    "Maréchal","Maricq","Marique","Marlier","Masschelein","Matthys","Maudoux","Mauhin","Meert","Meganck",
    "Melis","Mentens","Mercier","Mesmaeker","Michiels","Michielsen","Mignolet","Minne","Miseur","Moens",
    "Mommens","Monteyne","Mouton","Mullenders","Muys","Mylle","Neven","Ney","Nicolai","Noppe",
    "Nys","Olieslagers","Olivier","Opsomer","Ostyn","Overbergh","Pacolet","Paelinck","Paesmans","Palmans",
    "Pattyn","Paulis","Pauwels","Peeraer","Peers","Peirsman","Pelgrims","Pellens","Pepermans","Peters",
    "Pierard","Pieters","Pintelon","Pirson","Pletinck","Plomteux","Poels","Pollet","Poncin","Ponette",
    "Popelier","Potters","Praet","Prentice","Proost","Provoost","Putz","Raes","Raeymaeckers","Ramael",
    "Rans","Raoul","Raskin","Reynaert","Reynders","Ricquier","Rientjes","Rigaux","Robberechts","Rogge",
    "Roggeman","Rogiers","Romdenne","Rondelez","Roosen","Roppe","Rosenbaum","Rosseel","Rouffart","Ruelle",
    "Rutten","Sabbe","Saelens","Saeys","Sanders","Scheers","Schoofs","Schuermans","Segaert","Segers",
    "Simons","Sinnaeve","Smet","Smolders","Soenen","Soumillion","Sprimont","Staes","Stassen","Staut",
    "Steyaert","Stoop","Strobbe","Stroeykens","Stubbe","Stynen","Suykens","Swennen","Tastenhoye","Tegenbos",
    "Teugels","Thibaut","Thijs","Thijs","Thirifays","Tielemans","Timmerman","Timmermans","Tomsin","Troch",
    "Truyen","Tuts","Uyttersprot","Vanden Berghe","Vanden Broeck","Vandenberghe","Vandenweghe","Vanderhaeghen","Vanderlinden","Vandoorne",
    "Vansteenbrugge","Verbeke","Verbrugge","Verbrugghe","Verdoodt","Vergauwen","Vergote","Verheyden","Verhoeven","Vermant",
    "Vermeir","Vermeulen","Verminnen","Verniers","Verschueren","Verstrepen","Vervaeke","Verwilghen","Viaene","Vloebergh",
    "Volckaert","Volders","Vonck","Vos","Vossen","Vranckx","Vrancken","Vromant","Vuylsteke","Wauters",
    "Welvaert","Weyns","Wils","Winants","Witvrouw","Wouters","Wuyts","Wynants","Wyns","Yernaux",
]

# Genereer 10000 familienamen
PREFIXEN   = ["De ", "Van ", "Van de ", "Van den ", "Van der ", "Ver", "Ten ", "Ter ",
              "Op de ", "Uit de ", "Den ", "In de ", "Op 't ", "Uten "]
ROOTS_FAM  = [
    "aert","baert","beke","berg","boom","bos","broeck","broek","buurt","dale",
    "dam","dijk","donck","dorp","dyck","eik","eld","elm","els","erf",
    "gaard","gat","geer","geest","gracht","ham","heem","heide","helm","hof",
    "holt","hout","hoeve","kam","kamp","kavel","kerk","klei","kloof","koog",
    "laan","land","leek","lei","loo","loon","maas","meer","molen","moor",
    "mud","nes","nest","north","oord","park","poel","pol","put","rade",
    "rand","reed","riet","rode","roos","schoot","smet","steen","straat","stroom",
    "tuin","veld","ven","vliet","voorde","vos","waal","wal","wei","wijk",
    "woud","zijl","aard","achem","acker","ael","aele","aels","aert","aets",
    "agen","aghe","aghen","agher","aghers","aghes","aghet","aghev","aghew","aghex",
    "chem","ckx","dael","daele","daelen","daeler","daeles","daelet","daelev","daelew",
    "dael","daer","daere","daeren","daerer","daeres","daeret","daerv","daerw","daerx",
    "dele","delen","deler","deles","delet","delev","delew","delex","deley","delez",
    "dyck","dyckx","dyke","dyken","dyker","dykes","dyket","dykev","dykew","dykex",
    "eels","eelt","eeltx","eely","eelz","eem","eems","een","eens","eent",
    "egem","egem","egel","egele","egelen","egeler","egeles","egelet","egelev","egelew",
    "eide","eiden","eider","eides","eidet","eidev","eidew","eidex","eidey","eidez",
    "elm","elms","elmx","elmy","elmz","elo","elob","eloc","elod","eloe",
    "erdal","erdael","erdaele","erdaelen","erdaeler","erdaeles","erdaelet","erdaelev","erdaelew","erdaelx",
    "eren","erer","eres","eret","erev","erew","erex","erey","erez","erg",
    "erge","ergen","erger","erges","erget","ergev","ergew","ergex","ergey","ergez",
    "ergh","erghe","erghen","ergher","erghes","erghet","erghev","erghew","erghex","erghey",
    "ghel","ghele","ghelen","gheler","gheles","ghelet","ghelev","ghelew","ghelex","gheley",
    "ghem","gheme","ghemen","ghemer","ghemes","ghemet","ghemev","ghemew","ghemex","ghemey",
    "ghen","ghene","ghenen","ghener","ghenes","ghenet","ghenev","ghenew","ghenex","gheney",
    "hem","heme","hemen","hemer","hemes","hemet","hemev","hemew","hemex","hemey",
    "hout","houtem","houten","houter","houtes","houtet","houtev","houtew","houtex","houtey",
    "huys","huyse","huysen","huyser","huyses","huytet","huyse","huyten","huytex","huytey",
    "ijck","ijcke","ijcken","ijcker","ijckes","ijcket","ijckev","ijckew","ijckex","ijckey",
    "ijke","ijken","ijker","ijkes","ijket","ijkev","ijkew","ijkex","ijkey","ijkez",
    "inck","incke","incken","incker","inckes","incket","inckev","inckew","inckex","inckey",
    "ings","ingse","ingsen","ingser","ingses","ingset","ingsev","ingsew","ingsex","ingsey",
    "inne","innen","inner","innes","innet","innev","innew","innex","inney","innez",
    "ock","ocke","ocken","ocker","ockes","ocket","ockev","ockew","ockex","ockey",
    "oeck","oecke","oecken","oecker","oeckes","oecket","oeckev","oeckew","oeckex","oeckey",
    "oort","oorts","oortx","oorty","oortz","oos","oose","oosen","ooser","ooses",
    "ries","riese","riesen","rieser","rieses","rieset","riesev","riesew","riesex","riesey",
    "rijck","rijcke","rijcken","rijcker","rijckes","rijcket","rijckev","rijckew","rijckex","rijckey",
    "rode","roden","roder","rodes","rodet","rodev","rodew","rodex","rodey","rodez",
    "roose","roosen","rooser","rooses","rooset","roosev","roosew","roosex","roosey","roosez",
    "steen","steene","steenen","steener","steenes","steenet","steenev","steenew","steenex","steeney",
    "straat","straate","straaten","straater","straates","straatet","straaev","straaew","straaex","straaey",
    "uyts","uytse","uytsen","uytser","uytses","uytset","uytev","uytew","uytex","uytey",
    "veld","velde","velden","velder","veldes","veldet","veldev","veldew","veldex","veldey",
    "voorde","voorden","voordr","voordes","voordet","voordev","voordew","voordex","voordey","voordez",
    "wijs","wijse","wijsen","wijser","wijses","wijset","wijsev","wijsew","wijsex","wijsey",
    "wyn","wyns","wynx","wyny","wynz","wyne","wynen","wyner","wynes","wynet",
    "yck","ycke","ycken","ycker","yckes","ycket","yckev","yckew","yckex","yckey",
]
FRENCH_ROOTS = [
    "beau","belle","bon","brun","clair","court","dela","du","font","fort",
    "gard","grand","gros","haut","jean","jo","la","le","mal","mont",
    "noir","petit","plat","pont","riche","rouge","saint","sous","vill","bois",
    "bour","brie","camp","cham","char","cher","clé","col","com","côt",
    "cour","croix","dame","dom","doux","eau","écu","étang","fer","feu",
    "fil","fin","fleur","gai","gal","gate","gau","gay","gaz","gel",
    "gent","ger","glac","gle","glu","gnon","got","gou","gra","gri",
    "gui","hal","hêt","hiv","horn","île","jol","jon","jou","jul",
    "lar","lav","lion","lit","loc","lom","lou","lur","lux","lyc",
    "man","mar","mas","mat","maz","mer","mil","mir","mol","mos",
    "nat","nuit","ois","orf","our","oux","pad","pal","pan","par",
    "pas","pav","pech","pié","pil","pin","pip","pir","pis","piv",
    "pla","plom","poi","pom","por","pot","pou","pré","pro","pru",
    "pui","pur","puy","rac","rag","ram","ran","rap","ras","rat",
]

SUFFIXEN_FAM  = ["","s","x","t","n","rt","ux","eau","ier","in","et","el","ot","on","ant","ent","in","eux","ais","ois"]
SUFFIXEN_NL   = ["","s","en","er","man","mans","ens","ers","ts","ck","cks","ke","ken","kes","ket","ks","kt","kx"]

def genereer_familienamen(basis, doel):
    namen = list(dict.fromkeys(basis))

    # Stap 1: varianten met prefix + root
    random.shuffle(ROOTS_FAM)
    for pre in PREFIXEN:
        for root in ROOTS_FAM:
            n = pre + root.capitalize()
            if n not in namen:
                namen.append(n)
            if len(namen) >= doel:
                return sorted(namen[:doel])

    # Stap 2: Franse combinaties
    for root in FRENCH_ROOTS:
        for suf in SUFFIXEN_FAM:
            n = "Du" + root.capitalize() + suf
            if n not in namen: namen.append(n)
            n2 = "Le" + root.capitalize() + suf
            if n2 not in namen: namen.append(n2)
            n3 = "La" + root.capitalize() + suf
            if n3 not in namen: namen.append(n3)
            if len(namen) >= doel:
                return sorted(namen[:doel])

    # Stap 3: root + NL-suffix
    for root in ROOTS_FAM:
        for suf in SUFFIXEN_NL:
            n = root.capitalize() + suf
            if n not in namen and len(n) >= 4:
                namen.append(n)
            if len(namen) >= doel:
                return sorted(namen[:doel])

    # Stap 4: combinatie van twee roots
    random.shuffle(ROOTS_FAM)
    pairs = [(ROOTS_FAM[i], ROOTS_FAM[j]) for i in range(len(ROOTS_FAM)) for j in range(i+1, len(ROOTS_FAM))]
    random.shuffle(pairs)
    for r1, r2 in pairs:
        n = r1.capitalize() + r2
        if n not in namen and len(n) >= 5:
            namen.append(n)
        if len(namen) >= doel:
            return sorted(namen[:doel])

    return sorted(namen[:doel])

familienamen = genereer_familienamen(FAMILIENAMEN_BASIS, 10000)

# ═══════════════════════════════════════════════════════════════════════════════
# 4. STRATEN & GEMEENTEN  (ongewijzigd)
# ═══════════════════════════════════════════════════════════════════════════════
straten = [
    "Kerkstraat","Stationslaan","Groenlaan","Bosweg","Molenstraat","Parkavenue","Lindendreef",
    "Kasteelstraat","Veldweg","Bruggesteenweg","Rue de l'Église","Avenue des Fleurs",
    "Rue du Moulin","Chemin du Bois","Rue de la Gare","Boulevard du Parc","Allée des Tilleuls",
    "Rue Haute","Chaussée de Bruxelles","Rue du Château","Vossenlaan","Eikenlaan",
    "Antwerpsesteenweg","Gentsesteenweg","Brusselsesteenweg","Mechelsesteenweg",
    "Dorpsstraat","Schoolstraat","Nieuwstraat","Marktplein","Industrielaan","Ringlaan",
    "Bergstraat","Kapelstraat","Steenweg","Hoogstraat","Nieuwpoortsteenweg","Kortrijksesteenweg",
    "Leiestraat","Mandellaan","Olmendreef","Populierenlaan","Rozenlaan","Tulpenlaan","Wilgendreef",
    "Zandstraat","Akkerstraat","Beekstraat","Brugstraat","Dijkstraat","Esdoornlaan",
    "Avenue Louise","Rue Royale","Boulevard Anspach","Chaussée de Waterloo","Avenue de Tervueren",
    "Rue de la Loi","Avenue du Port","Boulevard du Régent","Rue Belliard","Avenue des Arts",
    "Place Sainte-Catherine","Rue du Marché aux Herbes","Rue des Bouchers","Rue Neuve","Rue de Namur",
]

gemeenten = [
    {"postcode": "1000", "naam": "Brussel"},
    {"postcode": "2000", "naam": "Antwerpen"},
    {"postcode": "9000", "naam": "Gent"},
    {"postcode": "3000", "naam": "Leuven"},
    {"postcode": "8000", "naam": "Brugge"},
    {"postcode": "4000", "naam": "Liège"},
    {"postcode": "5000", "naam": "Namur"},
    {"postcode": "6000", "naam": "Charleroi"},
    {"postcode": "7000", "naam": "Mons"},
    {"postcode": "1300", "naam": "Wavre"},
    {"postcode": "3500", "naam": "Hasselt"},
    {"postcode": "8500", "naam": "Kortrijk"},
    {"postcode": "1800", "naam": "Vilvoorde"},
    {"postcode": "2300", "naam": "Turnhout"},
    {"postcode": "9200", "naam": "Dendermonde"},
    {"postcode": "4700", "naam": "Eupen"},
    {"postcode": "6700", "naam": "Arlon"},
    {"postcode": "8900", "naam": "Ieper"},
    {"postcode": "3800", "naam": "Sint-Truiden"},
    {"postcode": "4800", "naam": "Verviers"},
    {"postcode": "2800", "naam": "Mechelen"},
    {"postcode": "9300", "naam": "Aalst"},
    {"postcode": "3600", "naam": "Genk"},
    {"postcode": "1400", "naam": "Nijvel"},
    {"postcode": "6800", "naam": "Libramont"},
    {"postcode": "5300", "naam": "Andenne"},
    {"postcode": "7500", "naam": "Doornik"},
    {"postcode": "2500", "naam": "Lier"},
    {"postcode": "1500", "naam": "Halle"},
    {"postcode": "1600", "naam": "Sint-Pieters-Leeuw"},
    {"postcode": "1700", "naam": "Dilbeek"},
    {"postcode": "1900", "naam": "Overijse"},
    {"postcode": "2100", "naam": "Deurne"},
    {"postcode": "2200", "naam": "Herentals"},
    {"postcode": "2400", "naam": "Mol"},
    {"postcode": "2600", "naam": "Berchem"},
    {"postcode": "2700", "naam": "Sint-Niklaas"},
    {"postcode": "2900", "naam": "Schoten"},
    {"postcode": "3100", "naam": "Rotselaar"},
    {"postcode": "3200", "naam": "Aarschot"},
    {"postcode": "3300", "naam": "Tienen"},
    {"postcode": "3400", "naam": "Landen"},
    {"postcode": "3700", "naam": "Tongeren"},
    {"postcode": "3900", "naam": "Pelt"},
    {"postcode": "4100", "naam": "Seraing"},
    {"postcode": "4200", "naam": "Oupeye"},
    {"postcode": "4300", "naam": "Waremme"},
    {"postcode": "4500", "naam": "Huy"},
    {"postcode": "4600", "naam": "Visé"},
    {"postcode": "4900", "naam": "Spa"},
    {"postcode": "5100", "naam": "Namur-Wierde"},
    {"postcode": "5200", "naam": "Gembloux"},
    {"postcode": "5400", "naam": "Ciney"},
    {"postcode": "5500", "naam": "Dinant"},
    {"postcode": "5600", "naam": "Philippeville"},
    {"postcode": "5700", "naam": "Fosses-la-Ville"},
    {"postcode": "6100", "naam": "Charleroi-Montignies"},
    {"postcode": "6200", "naam": "Châtelet"},
    {"postcode": "6300", "naam": "Fleurus"},
    {"postcode": "6400", "naam": "Fontaine-l'Évêque"},
    {"postcode": "6500", "naam": "Beaumont"},
    {"postcode": "6900", "naam": "Marche-en-Famenne"},
    {"postcode": "7100", "naam": "La Louvière"},
    {"postcode": "7200", "naam": "Frameries"},
    {"postcode": "7300", "naam": "Boussu"},
    {"postcode": "7400", "naam": "Soignies"},
    {"postcode": "7600", "naam": "Péruwelz"},
    {"postcode": "7700", "naam": "Mouscron"},
    {"postcode": "7800", "naam": "Ath"},
    {"postcode": "7900", "naam": "Leuze-en-Hainaut"},
    {"postcode": "8100", "naam": "Roeselare"},
    {"postcode": "8200", "naam": "Sint-Andries"},
    {"postcode": "8300", "naam": "Knokke-Heist"},
    {"postcode": "8400", "naam": "Oostende"},
    {"postcode": "8600", "naam": "Diksmuide"},
    {"postcode": "8700", "naam": "Tielt"},
    {"postcode": "9100", "naam": "Sint-Niklaas"},
    {"postcode": "9400", "naam": "Ninove"},
    {"postcode": "9500", "naam": "Geraardsbergen"},
    {"postcode": "9600", "naam": "Ronse"},
    {"postcode": "9700", "naam": "Oudenaarde"},
    {"postcode": "9800", "naam": "Deinze"},
    {"postcode": "9900", "naam": "Eeklo"},
]

# ═══════════════════════════════════════════════════════════════════════════════
# 5. SCHRIJVEN
# ═══════════════════════════════════════════════════════════════════════════════
def schrijf(bestandsnaam, data):
    pad = os.path.join(DATA_DIR, bestandsnaam)
    with open(pad, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  ✓ {pad}  ({len(data)} items)")

print("Genereren data-bestanden…")
schrijf("voornamen_m.json",  voornamen_m)
schrijf("voornamen_f.json",  voornamen_f)
schrijf("familienamen.json", familienamen)
schrijf("straten.json",      straten)
schrijf("gemeenten.json",    gemeenten)
print(f"\nKlaar – {len(voornamen_m)} voornamen M, {len(voornamen_f)} voornamen F, {len(familienamen)} familienamen")
