# -*- coding: utf-8 -*-
"""Reads a food buyer's first WhatsApp message with word lists, patterns and date sums. No AI.

read(message, today, order, arrives) -> {"kind", "spoiled", "accepts"}

Steps: Devanagari to Latin -> spelling repair -> sentences and clauses -> drop other
orders and quotes -> safety words -> count of spoiled boxes per item -> dates -> accepts.
"""
import re
import unicodedata
from datetime import date, timedelta

# ---------------------------------------------------------------- Devanagari
DEV = {
    # numbers
    "एक": "ek", "दो": "do", "तीन": "teen", "चार": "chaar", "पाँच": "paanch", "पांच": "paanch",
    "छह": "chhe", "छः": "chhe", "छ": "chhe", "छे": "chhe", "छै": "chhe", "दोनों": "dono", "दोनो": "dono",
    "तीनों": "teeno", "तीनो": "teeno", "चारों": "chaaro", "चारो": "chaaro", "पाँचों": "paancho",
    "पांचों": "paancho", "छहों": "chhaho", "छहो": "chhaho", "छओं": "chhaho", "आधे": "aadhe", "आधा": "aadha", "आधी": "aadhi",
    # quantity
    "सब": "sab", "सभी": "sabhi", "सारे": "saare", "सारी": "saari", "सारा": "saara", "पूरा": "poora",
    "पूरी": "poori", "पूरे": "poore", "बाकी": "baaki", "बाक़ी": "baaki", "शेष": "baaki", "सिर्फ": "sirf", "केवल": "sirf",
    "बस": "bas", "मात्र": "sirf", "ही": "hi", "भी": "bhi", "कोई": "koi", "कुछ": "kuch", "दूसरा": "doosra",
    "दूसरी": "doosri", "दूसरे": "doosre", "और": "aur", "एवं": "aur", "तथा": "aur", "लेकिन": "lekin", "मगर": "lekin",
    "पर": "par", "परंतु": "lekin", "किंतु": "lekin", "अलावा": "alawa", "छोड़कर": "chhodkar", "छोड़": "chhod", "सिवाय": "siway",
    # state
    "ठीक": "theek", "सही": "sahi", "सलामत": "salamat", "साबुत": "sabut", "अच्छी": "acchi", "अच्छे": "acche", "अच्छा": "accha",
    "सुरक्षित": "safe", "बची": "bachi", "बचा": "bacha", "बचे": "bache hue", "बच": "bach", "बचीं": "bachi",
    "टूट": "toot", "टूटा": "toota", "टूटी": "tooti", "टूटे": "toote", "टूटीं": "tooti", "फूट": "toot", "फूटा": "toota",
    "फूटी": "tooti", "फूटे": "toote", "चटका": "chatka", "चटकी": "chatki", "चटके": "chatke", "चटक": "chatak", "दरार": "daraar",
    "दरारें": "daraar", "टुकड़े": "tukde", "टुकड़ा": "tukda", "टुकड़ों": "tukdo", "चकनाचूर": "chaknachur", "चूर": "chur", "चूरा": "chura",
    "क्षतिग्रस्त": "damaged", "खंडित": "damaged", "खराब": "kharab", "क्रैक": "crack", "डैमेज": "damage", "डैमेज्ड": "damaged",
    "ब्रोकन": "broken", "टूटफूट": "toot", "ओके": "ok", "परफेक्ट": "perfect", "बेकार": "bekaar",
    "नहीं": "nahi", "नही": "nahi", "ना": "na", "न": "na", "मत": "mat", "बिना": "bina",
    # things
    "मग": "mug", "मग्स": "mugs", "कप": "cup", "प्लेट": "plate", "प्लेटें": "plates", "प्लेटों": "plates", "प्लेट्स": "plates",
    "जार": "jar", "जारों": "jars", "जार्स": "jars", "मर्तबान": "jar", "शीशी": "jar", "शीशियाँ": "jars", "शीशियां": "jars", "बोतल": "jar", "बोतलें": "jars",
    "कैंडल": "candle", "कैंडल्स": "candles", "कैंडलें": "candles", "मोमबत्ती": "candle", "मोमबत्तियाँ": "candles", "मोमबत्तियां": "candles", "मोमबत्तियों": "candles",
    "प्लांटर": "planter", "प्लांटर्स": "planters", "गमला": "gamla", "गमले": "gamle", "गमलों": "gamle", "पीस": "piece",
    "डिब्बा": "dabba", "डिब्बे": "dabbe", "डब्बा": "dabba", "डब्बे": "dabbe", "बॉक्स": "box", "पार्सल": "parcel", "पैकिंग": "packing", "पैकेट": "packet",
    "पैकेज": "package", "कार्टन": "carton", "सेट": "set", "जोड़ी": "jodi", "हैंडल": "handle", "काँच": "kaanch", "कांच": "kaanch",
    # glue
    "का": "ka", "की": "ki", "के": "ke", "को": "ko", "में": "mein", "मे": "mein", "से": "se", "है": "hai", "हैं": "hain", "था": "tha",
    "थी": "thi", "थे": "the", "थीं": "thi", "वाला": "wala", "वाली": "wali", "वाले": "wale", "तो": "toh", "अंदर": "andar", "निकला": "nikla",
    "निकली": "nikli", "निकले": "nikle", "हुआ": "hua", "हुई": "hui", "हुए": "hue", "गया": "gaya", "गई": "gayi", "गयी": "gayi", "गए": "gaye", "गये": "gaye",
    "अगर": "agar", "यदि": "agar", "लगा": "laga", "सोचा": "socha", "दिन": "din", "बार": "baar", "हफ्ते": "hafte", "हफ़्ते": "hafte", "घंटे": "ghante",
    "रुपये": "rupaye", "रुपए": "rupaye", "तारीख": "tareekh", "तारीख़": "tareekh", "साल": "saal", "लोग": "log",
    "पिछली": "pichli", "इस": "is", "यह": "ye", "ये": "ye", "अरे": "arre", "रुकिए": "ruko", "रुको": "ruko", "गलत": "galat", "ग़लत": "galat", "माफ़": "sorry", "माफ": "sorry",
    "असल": "actually", "असल में": "actually", "बल्कि": "balki", "हिस्से": "hisse", "हिस्सों": "hisse", "गायब": "gayab", "कम": "kam",
    # wants
    "नया": "naya", "नई": "nayi", "नयी": "nayi", "नए": "naye", "नये": "naye", "भेज": "bhej", "भेजें": "bhejo", "भेजिए": "bhejiye", "भेजिये": "bhejiye",
    "भेजो": "bhejo", "भेजना": "bhejna", "भेजने": "bhejne", "भिजवा": "bhijwa", "भिजवाएँ": "bhijwao", "भिजवाएं": "bhijwao", "भिजवाइए": "bhijwao", "भिजवाइये": "bhijwao",
    "चाहिए": "chahiye", "चाहिये": "chahiye", "बदल": "badal", "बदलकर": "badal", "बदले": "badle", "बदली": "badal", "रिप्लेस": "replace", "रिप्लेसमेंट": "replacement", "एक्सचेंज": "exchange",
    "रिफंड": "refund", "रिफ़ंड": "refund", "रीफंड": "refund", "पैसे": "paise", "पैसा": "paisa", "पैसों": "paise", "रकम": "paise", "राशि": "paise", "वापस": "wapas", "वापिस": "wapas", "लौटा": "lauta",
    "लौटाएँ": "lauta", "लौटाएं": "lauta", "लौटाइए": "lauta", "लौटा दें": "lauta", "दीजिए": "dijiye", "दीजिये": "dijiye", "दें": "dijiye", "दे": "de", "कर": "kar", "करें": "karo", "जरूरत": "zaroorat", "ज़रूरत": "zaroorat",
    "जगह": "jagah", "या": "ya", "वरना": "warna", "दोबारा": "dobara", "दुबारा": "dobara", "फिर": "phir",
    # time
    "पहले": "pehle", "तक": "tak", "कल": "kal", "परसों": "parso", "आज": "aaj", "सोमवार": "monday", "मंगलवार": "tuesday", "बुधवार": "wednesday",
    "गुरुवार": "thursday", "गुरूवार": "thursday", "बृहस्पतिवार": "thursday", "शुक्रवार": "friday", "शनिवार": "saturday", "रविवार": "sunday", "इतवार": "sunday",
    "जन्मदिन": "birthday", "बर्थडे": "birthday", "शादी": "shaadi", "सालगिरह": "anniversary", "एनिवर्सरी": "anniversary", "पूजा": "pooja", "दिवाली": "diwali", "दीवाली": "diwali", "दीपावली": "diwali",
    "मेहमान": "mehmaan", "गृहप्रवेश": "grihapravesh", "पार्टी": "party", "त्योहार": "festival", "होली": "holi", "राखी": "rakhi", "सगाई": "sagai", "समारोह": "function", "कार्यक्रम": "function",
    "रहे": "rahe", "रहा": "raha", "रही": "rahi", "होगा": "hoga", "होगी": "hogi", "अगले": "agle", "आने": "aane",
}
_CONS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
                 "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split()))
_VOW = dict(zip("अआइईउऊऋएऐओऔऑऍ", "a aa i ee u oo ri e ai o au o e".split()))
_MAT = dict(zip("ािीुूृेैोौॉॅ", "aa i ee u oo ri e ai o au o e".split()))


def _strip_nukta(s):
    return unicodedata.normalize("NFD", s).replace("\u093c", "")


_DEVN = {_strip_nukta(k).replace("ँ", "ं"): v for k, v in DEV.items()}


def _translit(w):
    out = []
    for i, c in enumerate(w):
        nxt = w[i + 1] if i + 1 < len(w) else ""
        if c in _CONS:
            out.append(_CONS[c])
            if nxt and nxt not in _MAT and nxt != "्":
                out.append("a")
        elif c in _MAT:
            out.append(_MAT[c])
        elif c in _VOW:
            out.append(_VOW[c])
        elif c == "ं":
            out.append("n")
    return "".join(out)


def _dev_word(m):
    w = _strip_nukta(m.group(0)).replace("ँ", "ं")
    return _DEVN.get(w) or _translit(w)

TYPO = {
    "nahi": "ni nhi nhii nhe nahe nahii nhin nai naai", "theek": "thk thik thikk teek tik theeek thek",
    "sahi": "shi shii sahii sai sahee", "toote": "tute tutte tuute ttute tootay tutey toothe tootey tuthe totte tutay", "toota": "tuta tutaa ttuta tota tootaa tuutaa tutha",
    "tooti": "tuti tutii tutti toothi", "toot": "tut tutt toott tuut toth tuth", "mugs": "mgs mugz muggs mugss maggs", "mug": "mg mugg",
    "plates": "plts pltes platez plets platess", "plate": "plt", "jars": "jrs jarz", "jar": "jr", "candles": "cndls cndles candls candels candals kandles cndlz candlz candlse", "candle": "cndl candl cndle candal",
    "planters": "plntrs plantrs plnters plantrz plantars", "planter": "plntr plantr plntar", "gamle": "gmle gamley", "gamla": "gmla",
    "pieces": "pices peices pcs pc's", "piece": "pc pice pis peice pes",
    "paise": "pese paisa pesa paisey pse psa pesy paisy pasa pase paiso", "wapas": "wpis wpas vapas wapis vapis waps wapsi vaps wps wapus wpass vapsi",
    "refund": "refnd rfnd refand refun rifund refnud refudn reefund rfund refubd refunnd ripund", "return": "rtrn retrn retun ritrn retrun rtn ritan",
    "replace": "rplc replc rplace repalce replase riplace rplce", "replacement": "replacment replacemnt rplcmnt replcement replacemnet rplacement",
    "karo": "kro krro kariye kijiye kijiyega krna", "kar": "kr krr", "kar do": "krdo kardo krdoo krdiye krdijiye kardijiye krdena kardena krdijie krdjiye krdiyega kardiyega",
    "bhej do": "bhjdo bhejdo bhj_do bhejdoo bhjdena bhejdena bhejdijiye bhjdijiye bhejdena bhjdiye", "bhej": "bhj bej bheg bhjj bejh", "bhejo": "bhjo bhejoo bejo",
    "bhijwa do": "bhijwado bhjwado bhijwadijiye", "de do": "dedo dedijiye dedena dedoo", "naya": "nya nyaa nyi nayi nai", "naye": "nye nyee nay",
    "chahiye": "chye chaiye chahye chiye chaye chahie chaheye chayie chaiyee chie cahiye chahiy chaie chaiya chahiyee", "kal": "kl kall", "parso": "prso parson prson parsoo prsn", "tak": "tk takk",
    "aaj": "aj aaaj", "pehle": "phle phele pahle pahele pehley pehele pehlay phley", "ghar": "ghr gharr", "mein": "me mai mei m main mn may", "hai": "h hy he hae hei haii hii", "hain": "hn hen hein hainn hian",
    "baaki": "bki baki bakii baqi bakki bqi baakii bakiya", "sab": "sb sabb sbb", "sabhi": "sbhi", "sirf": "srf sirff sif sirph", "wala": "wla vala wlaa", "wale": "wle vale wlae", "wali": "wli vali",
    "parcel": "prcl parcl pracel parsal parsel parcell", "packing": "pkng pcking pacing pakng paking pking pckng pekking", "box": "bx boxx", "dabba": "dba dbba daba", "dabbe": "dbbe dbe",
    "glass": "glas gls gilas", "crack": "crak crck krack crk", "cracked": "crckd crakd", "broken": "brokn brkn brken brokan borken brokken", "damage": "dmg damge damej dmage", "damaged": "dmgd dmged",
    "aaye": "aae aye aaaye aaey aay", "aaya": "aya aaaya", "aayi": "ayi aai", "gaye": "gye gy gae gaey", "gaya": "gya gyaa", "gayi": "gyi gai gyii", "rahe": "rhe rhy rhai", "raha": "rha", "rahi": "rhi rahii ri",
    "rehne": "rhne rahne rehnay rhney", "bol": "bl boll", "mera": "mra", "mujhe": "mje muje mjhe mujhy mujhay mjhy", "nikle": "nkle nikley nikale", "nikla": "nkla nikala", "nikli": "nkli nikali",
    "handle": "handl hndl handel hendle hndle", "matlab": "mtlb mtlab mtlub matlb", "please": "plz pls plzz plss pleas", "hua": "hwa huaa", "hue": "huye huey hui hwe",
    "ek": "ik eik ekk aik", "teen": "tn tin tiin teeen", "char": "chr chaar caar chaarr", "paanch": "pnch panch paach pach", "teeno": "teeeno tino 3no 3o tinon teenon tno 3on 3non tenno", "dono": "dno donno 2no 2o donon 2on 2non donu", "chaaro": "4o 4ro charo 4on chaaron charon chro caro charro 4no",
    "paancho": "5o 5cho pancho paanchon 5on", "chhaho": "6o 6ho chhe_ho chheo 6on", "chhe": "chh cheh chhay chay",
    "birthday": "bday bdy brthday birthdy bdayy birthdey budday budday brthdy b'day birtday bdae", "anniversary": "anivrsry anivrsary aniversary anniversry anivrsri annivrsry anivarsary", "shaadi": "shadi shdi shaddi",
    "pooja": "puja pja pujaa", "mehmaan": "mhman mehman mehmn mahmaan mehmaano mehmano", "sunday": "sndy sundy sundey sunde", "saturday": "strdy satrday saterday satday", "friday": "frdy fryday fridy", "monday": "mndy", "tomorrow": "tmrw tmrow tommorow tomorow tommorrow tmr 2moro 2mrw",
    "delivery": "dlvry dlivery delivry delevery dilivery", "but": "bt", "par": "pr per", "jo": "jjo", "order": "ordr oder ordar odr", "chalega": "chlega cllega chalga chlga chlegaa", "kuch": "kch kuchh kuj", "koi": "koii",
    "kaanch": "kanch kaach kach", "daraar": "drar darar daraad", "tukde": "tukre tukdey tkde tukray", "ghante": "ghnte", "log": "lg", "message": "msg", "usse": "usey", "bacha": "bcha", "bache": "bche", "bachi": "bchi", "aa rahe": "aarahe aarhe aarhy", "aa raha": "aaraha aarha", "aa rahi": "aarahi aarhi",
    "jaise": "jese jse", "lekin": "lkn lekn lkin", "andar": "andr andr", "want": "wnt", "money": "mny mony", "send": "snd", "new": "nw", "ghar pe": "gharpe", "sorry": "sry sory srry", "ruko": "ruk rko rukko", "diya": "dia dya", "gift": "gft", "dost": "dst",
    "tareekh": "tarikh tareek tarik trikh taarikh", "bahar": "bhr", "pichli": "pchli pichlii pichle pichla pchle pichhli pichhle", "baar": "bar br baari", "dusri": "dusre doosri doosre", "dukaan": "dukan dukn", "kuch bhi": "kuchbhi", "jo bhi": "jobhi",
    "aana": "ana", "aayenge": "aaynge aynge ayenge aaenge aenge", "dena": "dna", "kabhi": "kbhi", "sakta": "skta", "exchange": "exchng xchange", "poora": "pura puraa", "poori": "puri", "poore": "pure",
}
MORE_DEV = {"भाई": "bhai", "दूज": "dooj", "मम्मी": "mummy", "पापा": "papa", "सास": "saas", "ससुराल": "sasural", "रिश्तेदार": "rishtedar", "दावत": "dawat", "रहने": "rehne", "चलेगा": "chalega", "चलेगी": "chalega", "जो": "jo", "वो": "wo", "वह": "wo", "उसमें": "usme",
            "ऑर्डर": "order", "आर्डर": "order", "मंगाया": "mangaya", "मंगाए": "mangaye", "मंगवाए": "mangaye", "मंगवाया": "mangaya", "बोल": "bol", "कह": "keh", "कहा": "kaha", "पति": "husband", "हस्बैंड": "husband", "टेराकोटा": "terracotta", "ट्रे": "tray", "कटोरी": "bowl", "कटोरा": "bowl", "बाउल": "bowl", "फूलदान": "vase",
            "जाए": "jaye", "वाह": "wah", "दुकान": "dukaan", "मजबूत": "mazboot", "मज़बूत": "mazboot", "कितने": "kitne", "कितना": "kitna", "क्या": "kya", "भैया": "bhaiya", "मुझे": "mujhe", "हमें": "hame", "कूरियर": "courier", "कुरियर": "courier", "डिलीवरी": "delivery", "आए": "aaye", "आये": "aaye", "आया": "aaya", "आयी": "aayi", "आई": "aayi", "मतलब": "matlab",
            "रिटर्न": "return", "गिफ्ट": "gift", "गिफ़्ट": "gift", "देना": "dena", "देने": "dena", "घर": "ghar", "प्रवेश": "pravesh", "तीज": "teej", "दीजियेगा": "dijiye", "दीजिएगा": "dijiye", "दो-दो": "do", "सात": "saat", "आठ": "aath", "आठवां": "aath", "इंटैक्ट": "intact", "मिला": "mila", "मिले": "mile", "मिली": "mili", "मैं": "main_", "मैंने": "maine"}
for _k, _v in MORE_DEV.items():
    _DEVN.setdefault(_strip_nukta(_k).replace("ँ", "ं"), _v)

MORE_DEV2 = """कोकोनट=coconut नारियल=coconut बर्फी=barfi बरफी=barfi काजू=kaju कतली=katli बेसन=besan लड्डू=ladoo लड्डुओं=ladoo लड्‍डू=ladoo लडडू=ladoo नमकीन=namkeen आम=mango मैंगो=mango
अचार=achar आचार=achar पिकल=pickle ब्राउनी=brownie ब्राउनीज=brownie ड्राई=dry फ्रूट=fruit फ्रूट्स=fruit मेवा=mewa मेवे=mewa गुलाब=gulab जामुन=jamun टिन=tinc टीन=tinc डब्बों=dabbe डिब्बों=dabbe पैक=pack पैकेटों=packet
कीड़ा=keeda कीड़े=keede कीड़ी=keeda इल्ली=illi चींटी=cheenti चींटियां=cheenti चींटियाँ=cheenti बाल=baal कंकड़=kankar पत्थर=patthar कॉकरोच=cockroach मक्खी=makkhi फफूंद=fungus फफूंदी=fungus फफूँद=fungus फंगस=fungus फंगल=fungus
बदबू=badbu बदबूदार=badbu बू=badbu गंध=smell दुर्गंध=badbu स्मेल=smell महक=smell खट्टी=khatta खट्टा=khatta खट्टे=khatta झाग=jhaag बुलबुले=bubbles फूला=phoola फूली=phoola फूले=phoola फूल=phool सूजा=phoola
उल्टी=ulti उल्टियां=ulti उल्टियाँ=ulti उलटी=ulti दस्त=dast पेट=pet दर्द=dard बीमार=bimaar तबीयत=tabiyat तबियत=tabiyat बिगड़=bigad चक्कर=chakkar बुखार=bukhar डॉक्टर=doctor अस्पताल=hospital खाने=khane खाया=khaya खाई=khayi खायी=khayi खाए=khaye खाकर=khakar खाते=khate बाद=baad
फटा=phata फटी=phata फटे=phata फट=phat लीक=leak गीला=geela गीली=geela गीले=geela भीगा=bheega भीगी=bheega भीगे=bheega भीग=bheeg पिचका=pichka पिचकी=pichka पिचके=pichka पिचक=pichak पिघल=pighal पिघला=pighal पिघली=pighal पिघले=pighal
चपटा=chapta चपटे=chapta चपटी=chapta दबा=daba_hua दबे=daba_hua दब=dab कुचला=kuchla कुचले=kuchla कुचल=kuchal चूरा-चूरा=chura पाउडर=powder बिखरा=bikhra बिखरे=bikhra बिखरी=bikhra बिखर=bikhar सील=seel सीले=seel सीली=seel सीलन=seel खुला=khula खुले=khula खुली=khula तेल=tel चाशनी=syrup बह=beh ढक्कन=dhakkan ढीला=dheela
बासी=basi नरम=naram सड़=sad_gaya सड़ा=sad_gaya सड़ी=sad_gaya सड़े=sad_gaya स्वाद=swad टेस्ट=taste पसंद=pasand मीठा=meetha फीका=pheeka
अचानक=achanak शहर=shehar जा=ja जाना=jana जाऊंगी=jaungi जाऊँगी=jaungi जाऊंगा=jaunga निकल=nikal लेकर=lekar ले=le बेटी=beti बेटे=bete बच्चे=bachche बच्चों=bachche भाभी=bhabhi दीदी=didi बहन=behen खरीद=khareed खरीदने=khareedna खरीदना=khareedna लिया=liya लिए=liye लिये=liye ली=liya पड़ा=pada पड़े=pada पड़ी=pada
मंगाये=mangaye मंगवाये=mangaye मंगाई=mangaye मंगाना=mangana गई=gayi चुकी=chuki चुका=chuka हो=ho आ=aa मिला=mila हैम्पर=hamper हाथ=haath खाली=khali प्रसाद=prasad भंडारा=bhandara जनेऊ=function मुंडन=mundan चाहिए=chahiye चाहिये=chahiye कब=kab कहां=kahan कहाँ=kahan अभी=abhi नवंबर=nov दिसंबर=dec अक्टूबर=oct"""
for _p in MORE_DEV2.split():
    _k, _v = _p.split("=")
    _DEVN[_strip_nukta(_k).replace("ँ", "ं").replace("\u200d", "")] = _v.replace("_", " ")

# ---------------------------------------------------------------- food spelling
FOOD_TYPO = {
    "brownie": "browny browni brwnie brwni bronie brownee brwny brownies browniz bruni brawni brauni", "ladoo": "laddu laddoo ladu ladoos ldoo ldu lado laddo laddus laddoos ladduu lddu lduu laadu lddoo ladddu",
    "besan": "bsn besn basan beasan", "kaju": "kaaju kazu kju", "katli": "katlee kathli ktli kattli katlis barfi_kaju", "barfi": "burfi brfi barfee burfee barfis burfis brfee barfii", "coconut": "cocont cocnut coconutt nariyal naariyal coco cocunut ccnut",
    "namkeen": "nmkeen namkin nmkn namkeens nmkin namkeeen namkean namken mixture bhujia", "achar": "achaar aachar aachaar acchar achr", "pickle": "pikle pickel pickles pickl picle pikl", "mango": "aam mngo mangoes",
    "dry fruit": "dryfruit dryfruits dryfrut dryfrt mewa meva mewe drifruit", "fruit": "fruits frut frt fruts frute", "dry": "dri dryy", "gulab": "glab gulaab glb gulb", "jamun": "jamoon jamuns jamn jmn jamunn jaamun",
    "tinc": "tins", "pack": "packs pck paket pckt pkt packet packets paiket", "boxes": "boxs bxs boxess", "box": "bx boxx dibba dabba dabbo dabbe dibbe dibbo dabbon dibbon dba dbba dbbe dabbaa",
    "phata": "fata phati phate fati fate ftaa fta phta phatha phaata fataa", "phat": "fat ft pht", "geela": "gila gili gile geeli geele gela geelaa gele", "bheega": "bhiga bhigi bhige bheegi bheege bheegaa bhga bhege", "bheeg": "bhig bhg",
    "pichka": "pichki pichke pichkaa pchka pichaka pitchka", "pichak": "pchk pichk", "chapta": "chapti chapte chpta chptaa chipta chapata", "pighal": "pighla pighli pighle pigal pigla pgl pghl pighl pigle piglaa pighalkar melt melted melting meltd mlted",
    "chura": "choora chur choor churaa bhurbhura bhukka chuur chra", "daba": "dba dabaa dabi", "bikhra": "bikhri bikhre bikhar bikhr bikra", "seel": "sil seeli seele seela seelan silan", "leak": "leaked leaking leeked leek lik lik_ liik lek leke_ leakd leakage leakge leeked lkd",
    "crushed": "crush crushd crusd crshed crusshed kuchla kuchal kuchle kuchli kuchl", "dented": "dent dentd dents dentted", "soaked": "soked soaking sokd", "soggy": "sogy soggyy", "torn": "tear toren", "khula": "khuli khule khul",
    "fungus": "fungas fangus fungs phaphund fafund fafundi phaphundi fungal phaphoond fafoond fungius fngus fnggus mold mould moldy mouldy moulds molds", "badbu": "badboo bdbu badbo budbu badbuu bdboo durgandh stink stinks stinking stinky smelly foul rancid", "smell": "smel smll smells smelling smelt smeel mehak mahak mehek gandh",
    "khatta": "khatti khatte khati khata_ khtta khtti sour", "keeda": "kida kide keede keeda keede keedaa keera kira kire keere kidaa worm worms insect insects bug bugs larva larvae maggot maggots illi sundi weevil", "ulti": "ultee ultiyan ultiyaan ultiya vomit vomiting vomited vomitting vomitt puked puke omit_ ultyan", "bimaar": "bimar beemar beemaar bimr sick ill unwell",
    "phoola": "phula fula phuli fuli phule fule phooli phoole foola fuula swollen bloated puffed swelled bulging bulged swolen", "tabiyat": "tabiyet tbiyat tabyat tabeeyat tabiat tbyt", "nahi": "nhai nahn", "didi": "ddi", "puja": "pooja",
    "both": "bth boths", "crumbled": "crumbles crumbling crumbs crumb crumbld", "powder": "powdr pwdr powdery paudar pauder", "sticky": "stickyy chipchip chipchipa", "kharab": "khrab khrb kharb khraab kharaab", "damaged": "damagd", "chahiye": "chiyee", "farewell": "farwell farewel", "ghar": "gr",
    "shehar": "shehr sheher shahar shahr", "jana": "jaana jna", "ke": "k", "ki": "ky_", "se": "sy s", "kiya": "kia", "kya": "kyaa ky", "taste": "tast tasty_ teste", "hampar": "hampr", "sirf": "only just", "aur": "or_ n nd & and aor", "khareed": "kharid khrid khareedi khareede kharidi kharide kharida khareeda",
    "subah": "subh sbh", "hafte": "hfte hfto", "jaldi": "jldi jldii", "nikal": "nkl nikl", "gir": "gr_ girr", "patthar": "pathar patther pathr ptthar", "bahar": "bahr bhar_ baahar", "samajh": "smjh samjh", "bhool": "bhul", "soch": "sch", "main": "mn_", "chodo": "chhodo chhod_do", "squashed": "squished squash squashd", "stale": "basi baasi baasee stael", "wapas": "vaapas",
}
FIX = {}
for _d in (TYPO, FOOD_TYPO):
    for _k, _ws in _d.items():
        for _w in _ws.split():
            FIX[_w.replace("_", " ") if _w.endswith("_") else _w] = _k
for _w in "tin tiin par puja pooja and only just toh for per bar me an or ill in on at tear chr".split():
    FIX.pop(_w, None)
FIX.update({"and": "aur", "&": "aur", "me": "mein", "puja": "pooja", "pja": "pooja", "pr": "par", "ill": "bimaar", "tin": "tinc", "just": "sirf", "only": "sirf"})

KEY = ("dryfruit brownie ladoo besan namkeen coconut barfi achar pickle gulab jamun mango fungus badbu pichka pichak pighal bikhra bheega chapta crushed dented soaked soggy damaged broken leak crumbled "
       "powder kharab squashed smell swollen dabba khareed wedding anniversary birthday function monday tuesday wednesday thursday friday saturday sunday tomorrow yesterday delivery replacement refund "
       "cockroach tabiyat hospital doctor hamper farewell puncture melted shattered cracked spilled").split()
for _w in "phata toota geela bheega pichka chapta pighla bikhra khula nikla kuchla chura tuta".split():   # vowels left out: "chpte", "ftti"
    for _b in {_w[:-1], re.sub(r"[aeiou]", "", _w), re.sub(r"[aeiou]", "", _w.replace("ph", "f"))}:
        if len(_b) >= 3:
            for _e in ("a", "e", "i", "ey", "aa", "ee"):
                FIX.setdefault(_b + _e, {"tuta": "toota", "pighla": "pighal", "kuchla": "crushed"}.get(_w, _w))
KNOWN = set("spoiled spoilt spoil spilt spilling cracks smashed shattered damp moist flattened tattered fermented swelling smeared taken token tasty tested cakes caked beaten".split()) | set(KEY) | set(FIX) | set(FIX.values()) | set(("""pickup product problem brown plain fresh finger smile small spell special crash brush broke break bought brought think thank sample simple under wonder border order leave love
kabhi karib khabar karab bacha bache bachi packed packing picked place please power poor paper prepare gulabi damage double dabaya doctor function fungi monthly friends friend family sandwich second morning mummy mein maine
peeche pichli pichla pichle pichhle chhota chota chappal chapter better butter bhej bhejo bhejna bhajan kharcha khareed barbaad barfi barf bharosa brother besides basin person parson passion cooked cracker crackers covered cover discount count
saturday today tuesday tired thursday friday fridge weekend wait week working walking bheja bhejne bohot bikhre lekin likely locked looked look luck lakh leke lekar leker khula khali khaali light lift late laga lagaya tumhara tumne tomatoes temper jumbo german common hamper number member
smiling small smelled wala wahi woh leather letter later liter powder peder kahan kahin kharid kuchal kachra kachori kitchen melt metal medal mild mould delivered deliver deliverd replaced reply replied refuse refused badal badhiya bada badi baad bad bade
dono dona dena dinner diner danda""").split())


def _skel(w):
    w = w.replace("ph", "f").replace("ck", "k").replace("q", "k").replace("w", "v").replace("z", "j").replace("bh", "b").replace("dh", "d").replace("th", "t").replace("kh", "k").replace("gh", "g").replace("ch", "c")
    return re.sub(r"(.)\1+", r"\1", w[0] + re.sub(r"[aeiouyh]", "", w[1:]))


SKEL = {}
for _w in KEY:
    if len(_skel(_w)) >= 4 or _w in ("gulab", "jamun", "besan", "namkeen", "barfi", "brownie", "fungus", "dryfruit"):
        SKEL.setdefault(_skel(_w), _w)

ENGLISH_GUARD = re.compile(r"(ing|tion|ly|ness)$")


def _edit1(a, b):
    if abs(len(a) - len(b)) > 1 or a[0] != b[0]:
        return False
    if len(a) == len(b):
        d = [i for i in range(len(a)) if a[i] != b[i]]
        return len(d) <= 1 or (len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]])
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def _fix(w):
    if w in FIX:
        return FIX[w]
    if w in KNOWN or len(w) < 3 or not w.isalpha():
        return w
    if ENGLISH_GUARD.search(w) and len(w) > 6:
        return w
    if _skel(w) in SKEL and len(w) <= len(SKEL[_skel(w)]) + 2:
        return FIX.get(SKEL[_skel(w)], SKEL[_skel(w)])
    if len(w) >= 6:
        for k in KEY:
            if len(k) >= 6 and _edit1(w, k):
                return FIX.get(k, k)
    return w


NUMS = {"ek": 1, "one": 1, "do": 2, "two": 2, "teen": 3, "three": 3, "char": 4, "four": 4, "paanch": 5, "five": 5, "chhe": 6, "six": 6, "saat": 7, "seven": 7, "aath": 8, "eight": 8, "nine": 9, "ten": 10, "das": 10}
ALLOF = {"dono": 2, "both": 2, "teeno": 3, "chaaro": 4, "paancho": 5, "chhaho": 6}

ITEMS = {
    "kaju katli box": r"(kaju )?katli|kaju( ki)?( barfi)?", "besan ladoo box": r"(besan( ke| ka| wale)? )?ladoo|besan( wale| wala)?", "namkeen pack": r"namkeen",
    "mango pickle jar": r"(mango )?(ka |ke )?(pickle|achar)|mango", "brownie box": r"brownie", "dry fruit box": r"dry ?fruit", "gulab jamun tin": r"gulab ?jamun|jamun|gulab",
    "coconut barfi box": r"(coconut( ki| ka| wali| wale)? )?barfi|coconut( wali| wale)?",
}
CONT = r"(?:box|boxes|jars?|tinc|pack|shishi|bottles?|dabba|dabbe|barni|packet)"
OCC = (r"(birthday|anniversary|shaadi|wedding|marriage|engagement|sagai|roka|party|function|event|pooja|satyanarayan|katha|havan|hawan|bhandara|bhog|kirtan|jagran|farewell|housewarming|house warming|gri?ha? ?pravesh\w*|mehmaan|guests?|festival|tyoh?aar|"
       r"baby shower|godh ?bharai|haldi|mehe?ndi|sangeet|reception|mundan|naamkaran|namkaran|naming ceremony|kitty|dinner|lunch|get ?together|potluck|dawat|picnic|retirement|graduation|exhibition|ceremony|inauguration|opening|reunion|office do|vrat|tuition|annual day|in ?laws|sasural|rishtedar\w*|relatives|rishta|rishte wale|ladke wale|ladki wale|prasad|cousins?)")
FEST = {"diwali": (11, 8), "deepavali": (11, 8), "dhanteras": (11, 6), "bhai ?dooj": (11, 11), "bhaiya ?dooj": (11, 11), "govardhan": (11, 9), "chh?ath": (11, 15), "guru ?nanak\\w*|gurpurab": (11, 24), "christmas|xmas": (12, 25), "new year|naye saal|naya saal": (12, 31),
        "children'?s day": (11, 14), "karwa ?chauth": (10, 29), "dussehra": (10, 20), "tulsi vivah": (11, 21), "holi": (3, 4), "rakhi|raksha ?bandhan": (8, 28), "ganesh chaturthi": (9, 14), "onam": (8, 26)}
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
WD = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
HWD = {"somv?waar|somwar|somvar|somvaar": "mon", "mangal(?:waar|war|var|vaar)?": "tue", "budh(?:waar|war|var|vaar)?": "wed", "guru(?:waar|war|var|vaar)|veervar|brihaspativar|thurs|thur|jumeraat": "thu", "shukra?(?:waar|war|var|vaar)|jumma": "fri",
       "shani(?:waar|war|var|vaar)|satur": "sat", "ravi(?:waar|war|var|vaar)|it(?:waar|war|var|vaar)": "sun", "tues": "tue", "weds": "wed", "sundey|sndy": "sun"}

DMG = (r"(toot\w*|tuta|tuti|broken|broke|break|crack\w*|chatk\w*|daraar|damaged?|phata|phat|torn|ripped|burst|punctur\w*|crushed|squashed|smashed|shatter\w*|flattened|flat|chapta|pichka|pichak|dented|daba hua|dab|dabkar|dabke|leak|spilled|spilt|spill\w*|beh|bikhra|bikhar|geela|"
       r"bheega|bheeg|wet|soaked|soggy|damp|moist|seel|pighal|lump|halwa|chura|chaknachoor|chaknachur|tukde|powder|crumbled|mush|mushy|paste|pulp|kharab|barbaad|barbad|ruined|spoiled|spoilt|spoil|stale|expired?|sad gaya|sadi|sada hua|khula|dheela|loose|open|opened up|tatter\w*|"
       r"satyanash|bekaar|unusable|deformed|bent|mangled|destroyed|collapsed|sticky|messy|a mess|bad state|bad shape|bad condition|buri haalat|bura haal|halat kharab|disintegrated|dust|smeared|oily|patthar|rock hard|sukh gay\w|defective|galat haalat|wrecked|cracks|kachumar|bhurta|chutney|sat on|stepped on|run over|smushed|squeezed|battered|caved in|half empty|aadha khali|gir gay\w|beh gay\w|chhed|hole|holes|kachra|fell apart|falling apart|in pieces|chaknachur|liquid|oozing|dripping|not (?:in )?(?:edible|eatable|good condition))")
GOOD = r"(theek|sahi|fine|ok|okay|intact|perfect|safe|salamat|saabut|sabut|good|accha|acche|achha|acchi|achhe|achhi|badhiya|bach gay\w|bacha|bache|bachi|alright|unharmed|undamaged|okk|survived|surviv\w+|usable)"
NEG = r"(nahi|not|no|never|without|bina|isn't|wasn't|aren't|don't|didn't|doesn't|na|koi nahi|nothing|none|haven't|hasn't|neither|nor)"
PASTSHOP = re.compile(r"\b(pichl[ie] (baar|order|dafa|time|mahine|hafte|saal|diwali|wal[aei])|pichla (order|wala|parcel|box)|last (time|order|month|year|week|diwali|parcel)|previous\w*|pehle (bhi|wal[aei]|jo|ek)|earlier (order|time)|"
                      r"((?:kisi )?(dusr[aei]|doosr[aei]|aur)|another|other|different|some other) (\w+ )?(dukaan|shop|seller|page|website|store|brand|vendor|company)|kisi aur (se|jagah|dukaan)|amazon|flipkart|blinkit|zepto|swiggy|meesho|"
                      r"(friend|dost|saheli|neighbou?r|padosi|padosan|cousin|colleague)('s)? (ne|had|ordered|got|ka order|ke order|ka parcel))\b")
THISNOW = re.compile(r"\b(is baar|iss baar|is bar|this time|this order|is order|ab ki baar|abki baar|aaj|today|now|ab|abhi|yeh? wala|ye wal[aei])\b")


def _clean(msg):
    s = unicodedata.normalize("NFC", msg).lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\u200d", "").replace("\u200c", "")
    s = re.sub(r'"([^"]{1,200})"', lambda m: '"' + re.sub(r"[.,!?;।…]+", " ", m.group(1)) + '"', s)
    s = re.sub(r"\bnothing (but|except|other than|more than)\b", " fully ", s)
    s = re.sub(r"[०-९]", lambda m: str("०१२३४५६७८९".index(m.group(0))), s)
    s = re.sub(r"[।॥]", ". ", s)
    s = re.sub(r"[\u0900-\u0963\u0970-\u097f]+", _dev_word, s)
    s = re.sub(r"(\d),(\d{2,3})(?=\D)", r"\1\2", s)
    s = re.sub(r"(₹|\brs\.?|\binr)\s*\d+(\.\d+)?(/-)?|\b\d+(\.\d+)?\s*(/-|rs\b|rupees?|rupa?ya?e|rupay|rupiye|bucks|%|percent)", " ", s)
    s = re.sub(r"\b(order|ordr|odr|parcel|invoice|awb|tracking)\s*(no|number|id|num|nmbr)?\.?\s*(is|hai)?\s*[:#-]*\s*[a-z]{0,4}[-#]?\d{3,}\b|#\s*\w+", " order ", s)
    s = re.sub(r"\b[a-z]{0,4}-?\d{4,}\b", " ", s)
    s = re.sub(r"\b(\d)\s*/\s*(\d)\b", r"\1 out of \2", s)
    s = re.sub(r"\s/\s|\n+", " . ", s)
    s = re.sub(r"\b\d{1,2}[:.]\d{2}\s*(am|pm|baje)?\b|\b\d{1,2}\s*(am|pm|baje|bje)\b", " ", s)
    s = re.sub(r"\b(\d+) ?nos\b\.?", r"\1", s)
    s = re.sub(r"\bw/o\b", "without", s)
    s = re.sub(r"\.{2,}|…|\s[-–—]+\s?|[—–]", " , ", s)
    s = re.sub(r"[!?]*\?[!?]*", " ? . ", s)
    s = re.sub(r"[.!]+", " . ", s)
    s = re.sub(r"[,;:()]+", " , ", s)
    s = re.sub(r"[&+]", " aur ", s)
    s = re.sub(r"\b(\d{1,2})\s?(st|nd|rd|th)\b", r" DATE\1 ", s)
    s = re.sub(r"\b(\d+)([a-z]{2,})", r"\1 \2", s)
    s = re.sub(r"[^a-zA-Z0-9', .?\"]", " ", s)
    s = re.sub(r"\b(\w*?)([a-z])\2{2,}(\w*)\b", r"\1\2\3", s)
    s = re.sub(r'(")', r' \1 ', s)
    s = re.sub(r"\bchip ?chip\w*\b", "sticky", s)
    s = re.sub(r"\bcan ?not\b", "can't", s)
    s = re.sub(r"\b(dont|didnt|doesnt|isnt|wasnt|arent|cant|wont|havent|hasnt|werent|couldnt)\b", lambda m: m.group(1)[:-1] + "'t", s)
    s = re.sub(r"\btin(?= (box|boxes|dabb\w+|pack\w*|jars?|din|brown\w+|lad\w+)\b)|(?<=ke )tin(?= )(?=.{0,3}tin)", "teen", s)
    return re.sub(r"\s+", " ", s)


def _repair(msg):
    out = []
    for w in _clean(msg).split():
        out.append(w if w.startswith("DATE") else _fix(w))
    s = " " + " ".join(out) + " "
    s = re.sub(r"\bdry dry fruit\b", "dry fruit", s)
    s = re.sub(r"\bdry fruit fruit\b", "dry fruit", s)
    s = re.sub(r"\bdabba (?=(?:hua|hue|gaya|gaye|diya) )(?!hua hai (?:kharab|geela|toot))", "daba hua ", s)
    s = re.sub(r"\b(ek|one|1) (aur|more|or)\b", "another", s)
    s = re.sub(r"\b(?:ek|1|koi) bhi (?:box |jar |tinc |pack |dabba )?(?:\w+ )?(?:sahi|theek|salamat|saabut|sabut|accha) (?:\w+ )?nahi\b", "sab kharab", s)
    s = re.sub(r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|kal|parso) (?:ko )?nahi ,? ?(?=(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|kal|parso|DATE)\b)|\bnot (?:on )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow) (?:, )?(?:but |its |it's )?(?=on |monday|tuesday|wednesday|thursday|friday|saturday|sunday)", " ", s)
    s = re.sub(r"\bpack(?:ed|ing|aging)\b", "packing", s)
    s = re.sub(r"\b(ek ?dum|ek saath|ek baar|ek toh|ek to|ek number|one by one|ek ek|ek jais[aei]|no one|one thing|ek baat|ek cheez|one more thing|once|one big|one look|one lump|into one|ek lump|one solid|ek dusre|one another|each other|ek bada|ek hi lump|ek gola|one single gift|one single|ek hi gift|for one)\b",
               lambda m: " " + m.group(0).replace("ek ", "").replace("one ", "").replace(" one", "") + " ", s)
    return re.sub(r"\s+", " ", s)


# ---------------------------------------------------------------- whose words, which order
def _segments(s):
    """Clauses of the buyer's own statements about this order; [(sentence no, text)]."""
    s = re.sub(r'" ([^"]*) "', lambda m: " " + " ".join(re.findall(r"\b(?:" + "|".join(ITEMS.values()) + r")\b", m.group(1)) and [x.group(0) for x in re.finditer(r"\b(?:" + "|".join(ITEMS.values()) + r")\b", m.group(1))]) + " , ", s)
    segs, other = [], False
    for n, sent in enumerate(s.split(" . ")):
        if other and not re.search(r"\b(wo|usme|tab|that|they|it|uska|unka|then|un)\b", sent):
            other = False
        for c in re.split(r" , | (?=(?:the |my |aur )?(?:last|previous) (?:order|time|parcel)\b|(?:aur )?pichl\w+ (?:baar|order|time|wal\w)|i ordered from|(?:par|but|lekin|magar|jabki|though|however|whereas|while|is baar|iss baar|this time|isliye|so|because|kyunki) )", " " + sent + " "):
            if not c.strip(" ,"):
                continue
            c = " " + c.strip(" ,") + " "
            p = PASTSHOP.search(c)
            if p and not re.search(r"\b(is baar|this time|is order|this order)\b", c):
                other = True
                if re.search(r"\b(khareed\w*|le aay\w*|le liy\w*|mangwa liy\w*|bought|buy|purchase\w*)\b", c):
                    segs.append((n, c, "buy"))
                    continue
            elif other and (THISNOW.search(c) or re.match(r" (par|but|lekin|magar) ", c) and not re.search(r"\b(tab|then|wo)\b", c)):
                other = False
            segs.append((n, c, "other" if other else "own"))
    # "he said they are spoiled, but they are fine": the report gives way to the buyer's own words
    for i in range(len(segs) - 1):
        (n, c, w), (n2, c2, w2) = segs[i], segs[i + 1]
        if w == "own" and n == n2 and re.search(r"\b(said|says|saying|told|thinks?|thought|claims?|bola|boli|bole|bol rah\w|kaha|keh rah\w|kehti|kehta|lag rah\w|socha|laga)\b", c) and not re.search(r"\b(i|maine|mene) (said|told|bola|kaha)\b", c) \
                and re.match(r" (but|par|lekin|magar|though|however|jabki) ", c2) and re.search(r"\b(" + GOOD[1:-1] + r"|\d|ek|do|teen|sirf|one|two|three|dono|both)\b", c2):
            segs[i] = (n, c, "quote")
    return segs


HYPO = re.compile(r"\b(agar|if|in case|kahin|hope|darr?|worried|scared|might|would it|will it|will they|ho (jaata|jati|jate|jaye|jayega|jayegi)|jayega kya|to nahi (hoga|hogi|honge|ho jay\w+)|policy|usually|normally|guarantee|before ordering|order karne se pehle|how do you pack|how long|kitne din|shelf life)\b")


# ---------------------------------------------------------------- safety
S_HARD = r"\b(fungus|keeda|cockroach|lizard|chhipkali|makkhi|housefly|cheenti\w*|ants?|badbu|jhaag|foam\w*|froth\w*|fizz\w*|ferment\w*|bubbl\w+|ulti|loose motions?|dast|diarr?h?oea|diarrhea|food poison\w*|poisoning|pet (mein )?(\w+ )?(dard|kharab|gadbad|mein dard)|pet dard|stomach\w* (\w+ )?(ache|upset|pain|cramps?|infection)|upset stomach|stomach ?ache|tummy \w+|nausea\w*|nauseous|threw up|throwing up|cramps|phoola|phool (gay\w|kar|ke|gyi|rah\w)|bulg\w+|balloon\w*|gubbar\w+|puffy|hair strand|strand of hair|chuh\w+|rat droppings|droppings|green (spots|patches|layer)|white (fuzz|layer|patches|fuzzy)|fuzzy|safed (parat|rooh?i|jaala|jala)|har[aei] (daag|dhabb\w+|parat|rang)|sadne ki|itching|rashes|allergic reaction)\b"
S_SMELL = r"\b((bad|foul|sour|weird|strange|awful|terrible|horrible|funny|odd|off|rotten|pungent|nasty|disgusting|khatta|ajeeb|gandi|ganda|gandhi|buri|kharab|sadi|sad gaya|tez|chemical|alag|petrol|sabun|kerosene|musty)( \w+){0,2} (smell|odou?r|boo|bas)|smell( \w+){0,4} (bad|foul|sour|weird|strange|awful|terrible|horrible|funny|odd|off|rotten|pungent|nasty|disgusting|khatta|ajeeb|gandi|kharab|like)|smell (aa|aati|aa rahi|aaraha|maar|de) ?\w*|odou?r|boo aa|gone sour|turned sour|khatta (ho|pad) \w+|(barfi|ladoo|jamun|brownie|syrup|katli)( \w+){0,3} khatta|sad (gay\w|chuk\w))\b"
S_SICK = r"\b(bimaar|tabiyat|bukhar|fever|hospital|doctor|chakkar|dizzy|infection|unwell|throat|gala kharab|ghabrahat|admit\w*)\b"
ATE = r"\b(kha(ya|yi|ye|ne|kar|ke|te|li|liya)?|khaa\w+|khate|khaate|eat\w*|ate|tasted|had one|chakh\w*|having|consum\w+)\b"
S_FOUND = r"\b(baal|hair|kankar|kankad|patthar|stones?|pebble|plastic|glass|kaanch|metal|wire|taar|nail|keel|pin|staple\w*|thread|dhaga|rubber ?band|paper|kagaz|tooth|bandage|insect|feather|jute|lakdi|wood\w*|sui|blade|screw|mitti|sand|button)\b"
FOUND = r"\b(mila|mili|mile|nikla|nikli|nikle|found|inside|andar|in it|tha usme|dikha|dikhi|chhupa|stuck|embedded|usme|isme|in (the|my|one|a|this) (\w+ ){0,2}(barfi|ladoo|namkeen|pickle|achar|brownie|katli|jamun|fruit|food|sweet|mithai))\b"


def _negated(c, a, b):
    """Is the word at c[a:b] denied inside its clause?"""
    before, after = c[:a], c[b:]
    if re.search(r"\b(no|not|without|bina|never|na|neither|nor|didn't|isn't|wasn't|aren't|don't|doesn't|haven't|hasn't|nothing|none|nobody)\b( (any|a|is|was|the|even|kind|sort|of|koi|at|all|bad|sour|visible|sign|signs|got|been|are|were|has|have|or|aur|damaged|broken|really|exactly|open|leak|mein|sirf_)){0,5} $", before):
        return True
    if re.search(r"\b(kuch|koi|kahin|kisi)( \w+){0,3} nahi( \w+)? $", before):
        return True
    m = re.match(r"( (wagair\w*|vagair\w*|bhi|toh|to|jaisi|jaisa|cheez|baat|bilkul|hi|hua|hui|hue|koi|kuch|ya|aur|smell|daag|kuchh|kahin|ki|ka|ke|aa|rahi|raha|problem|dikkat|issue|gaya|gayi|gaye)){0,6} (nahi|nothing|none)\b", after)
    if m and not re.search(r"^ (nahi) (toh|to|kya|bol|bata|samajh)", after[m.start(3) - 1 if m.group(3) else 0:]) and not re.search(r"\b(ki|ka|ke) nahi$", m.group(0)):
        # "bheega hua, nahi khaya" - the negation must close the thought
        rest = after[m.end():].split()
        return not (rest and re.match(r"(kha\w*|chahiye|khol\w*|khul\w*|de|dena|diy\w|le|bhej\w*|soch\w*|expect\w*|pata|aa rah\w+|kar)$", rest[0]) and m.group(1) is None)
    return False


def _safety(segs):
    for n, c, who in segs:
        if who != "own" or HYPO.search(c):
            continue
        for rx in (S_HARD, S_SMELL):
            for m in re.finditer(rx, c):
                if _negated(c, m.start(), m.end()):
                    continue
                if re.search(r"\b(bubble ?wrap|dark(er)? smell|bubbly|smell (\w+ )?(good|great|nice|amazing|accha|acchi|badhiya))\b", c[max(0, m.start() - 3):m.end() + 20]):
                    continue
                if re.search(r"\b(from|se) (\w+ )?(kabaad|other shop)\b", c):
                    continue
                return True
        for m in re.finditer(S_FOUND, c):
            w = m.group(0)
            if w == "patthar" and re.search(r"patthar (jais|ki tarah|ho g|ban)", c):
                continue
            if w in ("plastic", "paper", "glass", "kaanch", "kagaz", "hair", "wood", "metal", "jute", "thread") and re.search(r"\b(wrap\w*|cover|bag|packing|pouch|jar|tape|outer|panni|bottle|sheet|lid|dhakkan|theli)\b", c) and not re.search(r"\b(piece|tukda|tukde|pieces) (of|mila|nikla|mile|nikle|mein)\b|\b(plastic|glass|kaanch|metal) (ka|ke|ki) (tukd\w+|piece)", c):
                continue
            if re.search(r"\bbaal baal\b", c) or w == "glass" and re.search(r"\bjar\b.*\b(broken|crack\w*|toot\w*)", c) and not re.search(FOUND, c):
                continue
            if re.search(FOUND, c) and not _negated(c, m.start(), m.end()) and not re.search(NEG + r" (mila|nikla|found)", c):
                return True
    # illness has to come from eating
    full = [(n, c) for n, c, w in segs if w == "own"]
    for i, (n, c) in enumerate(full):
        m = re.search(S_SICK, c)
        if not m or _negated(c, m.start(), m.end()):
            continue
        around = " ".join(x for _, x in full[max(0, i - 2):i + 2])
        if re.search(r"\b(bimaar|tabiyat|bukhar|doctor|hospital)\b.{0,40}\b(isliye|so|ke liye|because of|that's why|dekhne|milne)\b", around) and not re.search(r"\b(khane ke baad|kha ke|khakar|after eating|after having)\b", around):
            continue
        if re.search(ATE, around) and not re.search(r"\b(doctor|dr) (ne|said|has|told) (\w+ ){0,3}(mana|avoid|no|sugar)", around):
            return True
    return False


# ---------------------------------------------------------------- how many of what
def _tagitems(c, order):
    """Marks items of the order as <0>, <1>.. and other known sweets as <x>."""
    names = list(order)
    for nm, rx in ITEMS.items():
        if nm in names:
            c = re.sub(r"\b(" + rx + r")\b(?: (?:ka|ke|ki|wal[aei]|jo))*(?: (?:ek|1) (?=box tha))?(?: " + CONT + r"\b)?", " <%s> " % chr(65 + names.index(nm)), c)
    for nm, rx in ITEMS.items():
        if nm not in names:
            c = re.sub(r"\b(" + rx + r")\b(?: (?:ka|ke|ki))?(?: " + CONT + r"\b)?", " <x> ", c)
    return re.sub(r"\s+", " ", c)


def _num(w):
    if w.isdigit():
        return int(w)
    return NUMS.get(w)


NW = r"(?:\d|ek|one|two|do|teen|three|char|four|paanch|five|chhe|six|saat|aath)"


def _numbers(c, order):
    """Turns counts into N(k), 'k of n' into P(k,n), 'all' words into ALL."""
    c = re.sub(r"\bDATE\d+( (ko|november|nov|december|dec|october|oct)\w*)?", " ", c)
    c = re.sub(r"\b\d{1,2} (nov|dec|oct|jan|sep)\w*\b", " ", c)
    # 'do' as give / English do
    c = re.sub(r"\b(kar|bhej|de|bata|dila|karwa|bhijwa|lauta|wapas|bol|dekh|rehne|chhod|chodo|hata|bana|refund|replace|cancel|return|rakh|help|to|i|you|we|please|can|what|don't|didn't|must|will|should|jawab|how|not) do\b", r"\1 dox", c)
    c = re.sub(r"\bdo (you|i|we|something|it|this|the|not|na|naa|please|yaar|jaldi|let|they|check|needful)\b", r"dox \1", c)
    c = re.sub(r"\b(is|this|that|which|every|koi|good|new|fresh|another|someone|any|the last|last|the first|first) one\b", r"\1", c)
    U = r"(?:din|dino|days?|hafte|hafta|weeks?|months?|mahine|baar|times?|ghante|hours?|hrs?|minutes?|mins?|saal|years?|log|logo|people|friends?|dost|tareekh|date|stars?|photos?|pics?|videos?|messages?|calls?|layers?|orders?|bachche|kids|kg|gm|gram|g|side|corner|jagah|baje|pieces?|pics|lakh|hazaar|minute|sec|kaam|request|sawal|question|family|families|parcel|dukaan|shops?|hamper|gift|set|bhai|behen|sisters?|mehmaan|guests?|mithai|laddoos|daag|spots?|corners?|taraf|month|week|day|year|hour)"
    c = re.sub(r"\b" + NW + r"( (?:ya|to|se|or|-) " + NW + r")? (?:\w+ )?" + U + r"\b", lambda m: m.group(0) if re.search(r"<|box|jar|tinc|pack|mein|of|theek|sahi", m.group(0)) else " ", c)
    c = re.sub(r"\b" + NW + r" (ya|or|to|se) " + NW + r"\b", " SOME ", c)
    I = r"(?:<[A-H]>)"
    F = r"(?: (?:ke|ka|ki|the|my|your|these|total|hi|box|boxes|jars?|tinc|pack|wale|wali|wala|sab|of|jo|aaye|mangaye|the|were|hain|bheje))*"
    c = " " + c + " "
    c = re.sub(r"\b(" + NW + r")" + r"( " + I + r")?" + F + r"( " + I + r")? mein (?:se|sy|sirf)?(?: (?:pura|poora|poori|poore|sirf|bas|ka|ke|bhi|hi|mujhe|toh|to|jo|kam se kam|abhi))* ?(" + I + r" )?(?:ka |ke |ki )?(" + NW + r")\b(?! mein)",
               lambda m: " %s P%d_%d " % (m.group(2) or m.group(3) or m.group(4) or "", _num(m.group(5)), _num(m.group(1))), c)
    c = re.sub(r"\b(" + NW + r")( " + I + r")?" + F + r"( " + I + r")? mein se (dono|both|teeno|chaaro|sab|saare|poore|sabhi)\b", lambda m: " %s P%d_%d " % (m.group(2) or m.group(3) or "", _num(m.group(1)), _num(m.group(1))), c)
    c = re.sub(r"\b(" + NW + r")" + F + r"( " + I + r")?" + F + r" (?:out of|outof|of|from|among)" + r"(?: (?:the|my|these|those|total|all|your))* (" + NW + r")\b", lambda m: " %s P%d_%d " % (m.group(2) or "", _num(m.group(1)), _num(m.group(3))), c)
    c = re.sub(r"\b(?:out of|of)(?: (?:the|my|these|those|total|all|your))* (" + NW + r")( " + I + r")?" + F + r"(?: (?:i ordered|ordered|received|you sent|sent))? (?:sirf )?(" + NW + r")\b", lambda m: " %s P%d_%d " % (m.group(2) or "", _num(m.group(3)), _num(m.group(1))), c)
    c = re.sub(r"\b(" + NW + r") (?:ke|ka|ki) \1\b|\ball (" + NW + r")\b", " ALL ", c)
    c = re.sub(r"\b(?:sab|saare|saari|sabhi|all|every|each|har ek|poore ke poore) (?:ke |ki |ka )?(?:sab |saare )?", " ALL ", c)
    c = re.sub(r"\b(dono|both|teeno|chaaro|paancho|chhaho)( (?:ke|ki) \1)?\b", lambda m: " A%d " % ALLOF[m.group(1)], c)
    c = re.sub(r"\b(half|aadhe|aadha|aadhi)\b(?= (of |the |se |zyada )*(<|box|jar|tinc|pack))", " HALF ", c)
    c = re.sub(r"\b(some|kuch|few|kai|several|couple of|a couple|thode|kaafi|many|most|zyadatar)\b(?= (of |the |my |ke |ka )*(<|box|boxes|jars?|tinc|pack))", " SOME ", c)
    c = re.sub(r"\b(total )?(" + NW + r")( " + I + r")?" + F + r" mein se\b(?= [.,]| *$| (?!" + I + "))", lambda m: " %s " % (m.group(3) or ""), c)
    c = re.sub(r"\banother (?=(" + I + "|box|tinc|jar|pack))", " another N1 ", c)
    c = re.sub(r"\b(" + NW + r")\b", lambda m: " N%d " % _num(m.group(1)), c)
    c = re.sub(r"\b(a|an|single|akela|iklauta)(?= (whole |full |poora |single )?<)", " N1 ", c)
    c = re.sub(r"\b(baaki|rest|remaining|others)( (?:ke|ki|ka|of|the|sab|ALL|wale|bache|bachi))*( N(\d)| A(\d))?", lambda m: " N%s " % (m.group(4) or m.group(5)) if (m.group(4) or m.group(5)) else " REST ", c)
    return re.sub(r"\s+", " ", c)


def _damage(c):
    """Position of the first real damage word, or None."""
    for m in re.finditer(r"\b" + DMG + r"\b", c):
        w = m.group(0)
        if _negated(c, m.start(), m.end()):
            continue
        near = c[max(0, m.start() - 25):m.end() + 30]
        if re.search(r"\b(dil|bharosa|trust|heart|umeed|mood|naak|feeling|day|din|image|experience|service|night|occasion|party|function|kismat|time|naam|holiday|festival|pooja) (\w+ ){0,3}" + re.escape(w), near):
            continue
        if w in ("open", "khula", "loose", "flat", "sticky", "patthar", "dab", "beh", "break") and not re.search(r"\b(lid|dhakkan|seal|cap|leak|came|tha|the|hue|hai|hua|aaya|mila|nikla|arrived|was|is|ho|gay\w|jais\w*|already|box|pack|jar|crushed|cover)\b", c):
            continue
        if w in ("khula", "open") and re.search(r"\b(maine|mene|i|we|hum|humne|jab|when|bhai ne|mummy ne) (\w+ ){0,3}(khula|open)\b|\bkhula (toh|to)\b", c):
            continue
        if w in ("kharab", "bekaar") and re.search(r"\b(taste|swad|service|packing|delivery|flavou?r|behaviour|quality) (\w+ ){0,3}" + w, c):
            continue
        if w == "flat" and re.search(r"\b(my|mere|our|number) flat\b", c):
            continue
        if w == "powder" and re.search(r"powder (milk|sugar)|(milk|cocoa) powder", c):
            continue
        return m
    return None


CORR = re.compile(r"\b(sorry|ruko|wait|ek minute|oops|galat|actually|asal|correction|scratch that|my bad|phir se (dekha|gina)|dobara (dekha|gina|check)|dhyan se dekha|counted|checked again|recount\w*|turns out|balki|nahi nahi|no no|i mean|matlab|ab dekha|abhi dekha|gina)\b")


WANTORD = re.compile(r"\b(chahiye|bhej\w*|kaam chala|order (kiy\w*|kar\w*)|send|mangaye|mangaya|ordered|ka bola|ate|refund|paise|dena|leke|lekar|resend|replace\w*|replacement|naya|naye|new|need|want|khayi|khaya)\b")
TOK = r"<[A-H]>|\bP\d_\d\b|\bN\d\b|\bALL\b|\bA\d\b|\bREST\b|\bHALF\b|\bSOME\b"
EVERY = re.compile(r"\b(sab kuch|ALL (?:kuch|cheez\w*|things?|items?|products?|mithai|order)|everything|poora (?:order|saman)|entire order|whole order|har cheez|har item|every\w* (?:item|thing))\b")


def _state(c):
    """B(ad), G(ood) or None for a tagged clause, and the damage match."""
    if HYPO.search(c) or " ? " in c + " " and re.search(r"\b(kya|will|does|do|can|kab|how|dox)\b", c) and not re.search(r"\b(hua|aaya|gay\w|arriv\w*|mila|nikla|is this|kya hai)\b", c):
        return None, None
    if re.search(r"\b(outer|bahar (ka|wala|se)|bahar ke|carton|courier (box|packet)|upar (ka|wala))\b", c) and "<" not in c:
        return None, None
    dm = _damage(c)
    if dm:
        return "B", dm
    if re.search(r"\b(taste\w*|swad|flavou?r|pasand|meetha|sweet|service|laga|lagi|lage|liked?|quality|response|behaviour|experience)\b", c):
        return None, None
    for g in re.finditer(r"\b" + GOOD + r"\b(?! (se|tarah|baat|morning|evening|afternoon|night))", c):
        if re.search(r"\bnot (in )?(a )?$", c[:g.start()]) or re.match(r" (haalat mein |condition mein )?(nahi|na)( hai| hain| tha| the| nikl\w+| bach\w+| aay\w+)?\b(?! \w*pata)", c[g.end():]):
            return "B", g
        return "G", g
    return None, None


def _spoiled(segs, order):
    names, qty = list(order), list(order.values())
    idx = lambda t: ord(t[1]) - 65
    by = {k: [i for i, n in enumerate(names) if n.endswith(e)] for k, e in (("jar", "jar"), ("tinc", "tin"), ("pack", "pack"), ("box", "box"))}
    parts = []
    for n, c, w in segs:
        if w != "own":
            continue
        c = _numbers(_tagitems(c, order), order)
        for p in re.split(r" aur (?=(?:\S+ ){0,7}?(?:<[A-H]>|P\d_\d|[NA]\d|REST|ALL|" + DMG[1:-1] + r")(?: |$))", c):
            if p and p.strip():
                parts.append([n, " " + p.strip() + " "])
    # a piece that names things but says nothing about them belongs to the next piece
    i = 0
    while i + 1 < len(parts):
        (n, c), (n2, c2) = parts[i], parts[i + 1]
        if n == n2 and re.search(TOK, c) and _state(c)[0] is None and _state(c2)[0] and not WANTORD.search(c) and not CORR.search(c2) and not HYPO.search(c) \
                and ("<" not in c2 or len(c.split()) <= 7 and "<" in c and re.search(r"\bA\d\b|\bALL\b|\b(hain|are|were)\b", c2) and len(re.findall(TOK, c)) <= 2):
            parts[i:i + 2] = [[n, c + ("aur" if "<" in c2 else "") + c2]]
            i = max(0, i - 1)
        else:
            i += 1
    got, good, some, hurt, any_dmg = {}, {}, set(), set(), False
    last, prev = None, None     # last item talked about, state of the last statement
    for k, (n, c) in enumerate(parts):
        st, hit = _state(c)
        its = [idx(t) for t in re.findall(r"<[A-H]>", c)]
        toks = [t for t in re.findall(TOK, c) if t[0] != "<"]
        fixes = CORR.search(c) or re.search(r"\b(nahi|no|not)\b", c)
        if st == "B":
            any_dmg = True
            if (EVERY.search(c) or (k and EVERY.search(parts[k - 1][1]) and parts[k - 1][0] == n)) and not its and not re.search(r"\b(sticky|bikhra|state|mess|messy|mein bhar|oily|greasy|wet|geela|bheega|damp|over everything)\b", c):
                for j, q in enumerate(qty):
                    got.setdefault(j, q)
                prev = "B"
                continue
        if re.search(r"\b(kuch bhi|nothing|N1 bhi cheez|not N1 (thing|item)) (\w+ ){0,3}(nahi bach\w*|survived|usable|(theek|sahi) nahi|is intact|(is )?edible)\b", c):
            any_dmg = True
            for j, q in enumerate(qty):
                got.setdefault(j, q)
            continue
        if st is None and prev == "B" and toks and not WANTORD.search(c) and not HYPO.search(c) and (fixes or len(c.split()) <= 6 or re.search(r"\b(sirf|total|yaani)\b", c)):
            st = "B"
        if its:
            last = its[-1]
        if st is None:
            continue
        if st == "G" and its and not toks and re.match(r" (but|par|lekin|magar|though) ", c) and not got and set(its) >= hurt:
            hurt, any_dmg = set(), False      # box a little pressed, sweets fine
            continue
        who = list(dict.fromkeys(its))
        if not who:
            for w, cand in by.items():
                if re.search(r"\b" + w + r"(s|es)?\b", c) and cand:
                    who = [last] if last in cand else cand[:] if len(cand) == 1 else []
                    if not who and w != "box":
                        who = cand[:1]
                    break
        if not who and last is None and k + 1 < len(parts) and toks:
            who = [idx(t) for x in parts[k + 1:k + 5] for t in re.findall(r"<[A-H]>", x[1])][:1]
        ps = [t for t in toks if t[0] == "P"]
        if ps and not its:
            j = [i for i, q in enumerate(qty) if q == int(ps[0][3])]
            if who and qty[who[-1]] != int(ps[0][3]) and len(j) == 1 or not who and last is None and len(j) == 1:
                who = j
        if not who and last is not None and (toks or not re.search(r"\b(parcel|sab|cheez\w*|saman|things|stuff|packing|items?|order)\b", c)):
            who = [last]
        if not who and len(names) == 1:
            who = [0]
        if not who:
            continue
        if k and parts[k - 1][0] == n and got and re.search(r"\bN\d (of (them|these|those|which)|(in|un) mein se|mein se) ", c):
            continue
        c2 = re.sub(r"\bnot (?:sirf )?[NA]\d\b|\b[NA]\d(?: box| boxes| <[A-H]>)? nahi\b(?! (?:bach|theek|sahi))", lambda m: re.sub(r"[NA]\d|not|nahi", "_", m.group(0)), c)
        c2 = re.sub(r"\bN\d (?:\S+ )?(?:mangaye|ordered|order kiy\w*|order kar\w*|the|thi)\b(?= .)|\b(?:ordered|mangaye|bought) (?:the )?N\d\b", lambda m: re.sub(r"N\d", "_", m.group(0)) if len(toks) > 1 or WANTORD.search(m.group(0)) else m.group(0), c2)
        seq = [(m.start(), m.group(0)) for m in re.finditer(TOK, c2)]
        pos = [(p, idx(t)) for p, t in seq if t[0] == "<"]
        bads = [m.start() for m in re.finditer(r"\b" + DMG + r"\b", c2) if not _negated(c2, m.start(), m.end())]
        goods = [m.start() for m in re.finditer(r"\b" + GOOD + r"\b", c2)] if bads else []
        found = {}
        for q_, (p, t) in enumerate(seq):
            if t[0] == "<":
                continue
            s1 = st
            if goods:
                d = lambda xs: min((x - p if x > p else (p - x) * 2) for x in xs)
                s1 = "G" if d(goods) < d(bads) else "B"
            if pos:
                after_item = q_ and seq[q_ - 1][1][0] == "<"
                i = min(pos, key=lambda x: x[0] - p if x[0] > p else (p - x[0]) * (1.0 if after_item and t[0] in "PA" else 1.6))[1]
            else:
                i = who[-1]
            q = qty[i]
            v = None
            if t[0] in "PN":
                v = int(t[1])
            elif t == "ALL":
                v = q
                if len(who) > 1 and q_ and not [1 for p2, t2 in seq[q_ + 1:] if t2[0] == "<"]:
                    for j in who:
                        found.setdefault(j, (s1, qty[j], 1))
                    continue
            elif t[0] == "A":
                v = int(t[1])
                if len(who) == v and v > 1 and (not pos or p > pos[-1][0] or p < pos[0][0] and q != v):
                    for j in who:
                        if j not in found and (qty[j] == 1 or j in got):
                            found[j] = (s1, got.get(j, 1), 1)
                        elif j not in found and s1 == "B":
                            some.add(j)
                    continue
            elif t == "HALF":
                v = q // 2 if q % 2 == 0 else None
            elif t == "REST":
                ref = good.get(i) if s1 == "B" else got.get(i)
                if ref is None and i in found and found[i][0] != s1:
                    ref = found[i][1]
                if ref is not None:
                    v = q - ref
            elif t == "SOME" and s1 == "B":
                some.add(i)
            if not v or v > q:
                continue
            if t == "ALL" and i in got and got[i] < q and not pos and not fixes and not any(CORR.search(x[1]) for x in parts[max(0, k - 2):k + 1]):
                continue
            if s1 == "G":
                good[i] = v
                if re.search(r"\b(sirf|hi|bas)\b", c2) and i not in got and v < q:
                    found.setdefault(i, ("B", q - v, 0))
                    any_dmg = True
                continue
            if i in found and found[i][2] == 2 and t[0] != "P" and found[i][0] == "B":
                continue
            found[i] = (s1, v, 2 if t[0] == "P" else 1)
        more = re.search(r"\bN\d (aur|more)\b|\banother (N\d|<)|\baur N\d (bhi )?<|\baur (bhi )?N\d\b", c2) and "P" not in "".join(t for _, t in seq)
        for i, (s1, v, _) in found.items():
            if s1 != "B":
                continue
            if more and i in got and got[i] + v <= qty[i]:
                v += got[i]
            if i in got and t[0] == "N" and not fixes and not CORR.search(c) and v == 1 and got[i] > 1 and not more:
                continue
            got[i] = v
            some.discard(i)
        prev = st
        if st == "B":
            for i in who:
                tag = "<%s>" % chr(65 + i)
                if i in found:
                    continue
                at = c2.find(tag)
                if at >= 0:
                    if re.search(r"\b(from|se|par|over|on|onto|except|chhod\w*|alawa|by) (the |ALL |_ )?$", c2[:at]) or re.match(r" (par|pe|theek|sahi|fine|ok|intact|is fine|are fine|chhod\w*|ke alawa|ka (oil|tel|syrup)|oil|syrup)\b", c2[at + 3:]):
                        continue
                hurt.add(i)
    for i in hurt:
        if i not in got and qty[i] == 1 and i not in some:
            got[i] = 1
    if any(re.search(r"\b(haven't|not|nahi|don't|idk) (\w+ )?(opened|khola|checked|sure|know|counted|gina|pata) (which|kaun\w*|kitn\w*|how many|all|sab|everything|yet)", c) for _, c in parts):
        got = {}
    left = {i for i in some | hurt if i not in got}
    if some - set(got):
        got = {}
    return {names[i]: got[i] for i in sorted(got)}, any_dmg, left


# ---------------------------------------------------------------- dates
def _day(txt):
    m = re.search(r"(\d{1,2})\s+([A-Za-z]{3})", txt)
    return date(2026, MONTHS[m.group(2).lower()], int(m.group(1)))


ORDERED = r"\b(order (kiy\w*|kar\w*|placed|dated|dala|diya|tha)|ordered|placed|paid|payment|dated|mila|mili|mile|received|aaya|aayi|aaye|arrived|delivered|deliver|pahunch\w*|reached|bheja|dispatch\w*|shipped|came|kiya tha|khola|opened|mangaya|mangwaya|liya tha|booked|reply|jawab|call|message)\b"
NEED = r"\b(jana|jaana|ja rah\w+|jaa rah\w+|jaungi|jaunga|jayenge|jaenge|jau|going|visit\w*|taking|carry\w*|travel\w*|leav\w+|flight|train|aa rah\w+|aarah\w+|aane wal\w+|aayenge|aaenge|aana|coming|arriving|come over|serve|gift|dena|deni|dene|chahiye|need\w*|for|le (ke|kar)? ?ja\w+|leke|lekar|bhej\w+|nikal\w*|chadh\w+|rakh\w+|baant\w*|distribut\w*|offer|bhog|host\w*|celebrat\w*|due|hai|is|hosting|move|moving|shift\w*)\b"
LEAVE = r"\b((shehar|city|town|desh|india|station) (se |ke )?(bahar|chhod\w*)|out of (town|station|city|country|india)|abroad|bahar ja\w* rah\w+|going away|flying|flies|fly out|flight|leaving|leaves|gaon ja\w*|native|vacation|hostel (ja|wapas|nikal)\w*|travel\w*|train hai|nikal rah\w+|nikal ja\w+|(shift|move|moving) (ho|to|out|kar)\w*|shifting|chutti|closed for|ghar (band|lock)|nobody (will be )?(at )?home|no one (will be )?(at )?home|ghar (par|pe) koi nahi|won't be (at )?(home|here|in)|trip)\b"


def _dates(c, today, past):
    """All dates named in a clause, as (date, words)."""
    out, c = [], c.replace("DATE", "date")
    for m in re.finditer(r"\bdate(\d{1,2})(?: (?:of )?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*)?|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* (?:date)?(\d{1,2})\b|\b(\d{1,2}) (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|\b(\d{1,2}) (?:tareekh|date)\b|\b(\d{2}) (?=ko\b|tak\b|se pehle\b)", c):
        g = m.groups()
        d = int(g[0] or g[3] or g[4] or g[6] or g[7])
        mon = g[1] or g[2] or g[5]
        try:
            if mon:
                x = date(2026, MONTHS[mon], d)
                if (today - x).days > 200:
                    x = date(2027, MONTHS[mon], d)
            else:
                x = date(2026, today.month, d)
                if x < today and not past:
                    x = date(2026 + (today.month == 12), today.month % 12 + 1, d)
        except ValueError:
            continue
        out.append((x, m.start()))
    for rx, w in list(HWD.items()) + [(k + r"(?:day|nesday|sday|rsday|urday)?", k) for k in WD]:
        for m in re.finditer(r"\b(" + rx + r")\b", c):
            if w == "sun" and re.search(r"\b(sun|suno) (lo|na|ke|kar|rah)", c[m.start():m.start() + 12]):
                continue
            k = (WD[w] - today.weekday()) % 7 or 7
            if past:
                k = k - 7 if k != 7 else -7
            elif re.search(r"\b(next|agle|agli) $", c[:m.start()]) and k <= 2:
                k += 7
            out.append((today + timedelta(k), m.start()))
    sg = -1 if past else 1
    for m in re.finditer(r"\b(kal|parso|narso|tomorrow|day after tomorrow|day after|yesterday|day before yesterday|aaj|today|tonight|weekend|(next|agle|agli) (week|hafte|month|mahine)|(is|iss|this) (week|hafte)|(week|hafte|month|mahine) (end|ke end)|(\d+|ek|do|teen|char|paanch|two|three|four|five|a|few) (din|dino|days?|weeks?|hafte|hafta)( (mein|baad|ke andar|later|left|bache|time))?)\b", c):
        w = m.group(0)
        off = {"kal": sg, "parso": 2 * sg, "narso": 3 * sg, "tomorrow": 1, "day after tomorrow": 2, "day after": 2, "yesterday": -1, "day before yesterday": -2, "aaj": 0, "today": 0, "tonight": 0}.get(w)
        if off is None:
            if w == "weekend":
                off = (5 - today.weekday()) % 7
            elif re.match(r"(next|agle|agli) (month|mahine)", w):
                off = 25
            elif re.match(r"(next|agle|agli) ", w):
                off = 7 - today.weekday() if today.weekday() < 5 else 5
                off = max(off, 5)
            elif re.search(r"end|week|hafte", w) and not re.match(r"(\d|ek|do|two|teen|three|a |few)", w):
                off = max(1, 6 - today.weekday())
            else:
                if not re.search(r"(mein|baad|andar|later|left|bache|time)$", w) and not re.search(r"\b(in|within|after|sirf) $", c[:m.start()]) or re.search(r"\b(pehle|ago)\b", c[m.end():m.end() + 8]):
                    continue
                k = m.group(8)
                k = int(k) if k.isdigit() else NUMS.get(k, 1 if k == "a" else 3)
                off = k * (7 if re.search("week|haft", w) else 1)
        out.append((today + timedelta(off), m.start()))
    return out


BOUGHT = re.compile(r"\b(khareed\w* (liy\w|liye|li|lii|pad\w|lay\w|kar)|(khareedna|khareedne|lena|mangana|mangwana|lana|laana) pad\w*|(dukaan|market|bazaar|bazar|halwai|shop|store|local|kahin aur|bahar) (\w+ )?se (\w+ ){0,4}(le liy\w|le aay\w|liya|liye|li|mangwa liy\w|mangwa li|la diy\w|le li)|"
                    r"(had to|have|already|already have|has|we've|i've) (\w+ ){0,3}(buy|bought|purchased?|get|gotten|arranged|ordered) (\w+ ){0,4}(another|other|else\w*|some|from|local|new|ladoo|barfi|brownie|namkeen|sweets?|mithai|jamun|pickle|replacement|gift|different|instead)|bought (\w+ ){0,4}(from|elsewhere|instead|another|locally)|(doosra|dusri|dusra|doosri|alag|naya) (\w+ )?(gift|mithai|box) (\w+ )?(le liy\w|liya|khareed\w*|arrange|de diy\w)|arrange (kar liy\w|ho gay\w)|intezaam (kar liy\w|ho gay\w)|made alternate|alternate arrangement)\b")
NOWANT = re.compile(r"\b((dobara|phir se|naya|naye|replacement|fresh|ab|again|doosra|dusra|resend|aur|wapas) (\w+ ){0,4}(mat (bhej\w*|karna)|nahi (chahiye|chaiye|mangwa\w*|manga\w*|lena|lungi|lunga|lenge|khana|khaung\w))|(nahi chahiye|mat bhej\w*) (\w+ ){0,2}(dobara|ab|naya|replacement|phir se)|(don't|do not|no longer|not) (\w+ )?(want|need|send|bother|interested) (\w+ ){0,5}(replacement|again|anymore|any more|another|new|resen\w*|more|them|it|same)|no longer (want|need|\w+ use)|"
                    r"no (use|point) (\w+ ){0,3}(now|sending|resending|again|replacement|to me)|(ab|kisi) (\w+ ){0,3}(kaam ka nahi|kaam ke nahi|fayda nahi|matlab nahi|zaroorat nahi)|(ab )?(zaroorat|jarurat|zarurat) (hi )?nahi|kya fayda|bharosa (\w+ ){0,3}nahi|lost (all )?(trust|faith)|(mann|man|mood) (hi )?(\w+ )?(nahi|bhar gay\w|uth gay\w)|never (order|buy|want)\w*|(aage se|ab se|kabhi|phir kabhi) (\w+ ){0,3}nahi|please don't send|too late|bahut late|already over|won't (help|be of))\b")
PASTEV = re.compile(r"\b(" + OCC + r"|diwali|occasion|prasad|christmas|bhai ?dooj|chhath|dhanteras)('s)?( \w+){0,3}? (ho (bhi )?(gay\w|chuk\w)|nikal (bhi )?(gay\w|chuk\w)|khatam|over|is done|got over|beet \w+|chala gay\w|chali gayi|gone|passed|(kal|parso|aaj|yesterday)( \w+)? (tha|thi|hi thi|hi tha)\b|(\w+ )?(tha|thi|the) (kal|aaj|parso|yesterday|today)\b(?! (ke|se|hi order))|was (\w+ )?(yesterday|last|today|this morning|on|over)|had (already )?(been|passed)|ended|finished)\b"
                    r"|\b(kal|parso|aaj subah|yesterday) (\w+('s)? ){0,4}" + OCC + r"( \w+){0,2} (thi|tha)\b(?! (ke|aur))|\byesterday was (\w+ ){0,4}" + OCC + r"|\b(empty ?handed|khali haath)\b|\b(mehmaan|guests?) (\w+ ){0,3}(chale gaye|left|aa ke chale|aakar chale|came and|have left|gone)|\bmissed (the|my) (\w+ )?" + OCC)
WHOLE = re.compile(r"\b(hamper|(gift|poora|pura|whole|entire|full|complete) (set|combo|gift|hamper)|gift (set|box) (\w+ ){0,3}(tha|banana)|(poora|pura|poori|saara|sara|whole|entire|complete|full) (order|saman|parcel|gift|cheez|thing|plan|set) (\w+ ){0,4}(bekaar|useless|waste|barbaad|kaam ka nahi|ruined|spoiled|kharab|of no use|no use|pointless|meaningless)|"
                   r"(baaki|rest|remaining|others?|bacha hua) (\w+ ){0,6}(kya kar\w*|kisi kaam|useless|no use|of no|bekaar|kaam ka nahi|kaam ke nahi|waste|pointless|what will|nahi chahiye|not needed|faltu)|(what|kya) (\w+ ){0,5}(do|karu\w*|kare\w*|karungi|karunga) (\w+ ){0,3}(rest|baaki|others|remaining)|(sab|saare|all) (\w+ ){0,4}(ek saath|together|as one|matching|same)|as one (gift|set)|(ek hi|single|one) (gift|hamper|set)|empty ?handed|khali haath|(doosra|dusra|naya|another|different|new|alag|other) (\w+ )?gift|adhoora|incomplete|none of (it|this|them) is (of )?(any )?use|sab (\w+ )?bekaar)\b")
ASKNEW = re.compile(r"\b((dobara|phir se|naya|naye|nayi|fresh|new|replacement|another|again) (\w+ ){0,4}(bhej\w*|send|chahiye|de do|dila\w*|mil|please)|(send|resend|bhej\w*|ship|replace) (\w+ ){0,5}(again|dobara|new|fresh|replacement|another|naya|naye)|replace (kar|it|them|karo)|resend|badal (do|dijiye|ke))\b")
ANYTHING = re.compile(r"\b(jo (bhi )?(aapko )?(\w+ )?(aasaan|theek|sahi|easy|possible|suit)|(dono|kuch bhi|jo bhi|either|anything|whatever|any) (\w+ ){0,4}(chalega|chalegi|fine|works|ok|okay|convenient|easier|easy)|koi (dikkat|problem|jaldi|hurry|rush) nahi|no (hurry|rush|urgency)|up to you|aap dekh|your call)\b")


def _accepts(s, segs, today, arrives, spoiled, order):
    occasion_in_time = late = past_event = leave_late = False
    sents = {}
    for n, c, w in segs:
        if w not in ("other", "quote"):
            sents.setdefault(n, []).append(c)
    texts = [" " + re.sub(r"\s+", " ", " , ".join(x.strip() for x in v)) + " " for v in sents.values()]
    if arrives < today:
        arrives = date(arrives.year + 1, arrives.month, arrives.day)
    # long messages without full stops are cut at joining words, so tenses do not mix
    texts = [" , ".join(x if len(x.split()) < 25 else re.sub(r" (?=(?:aur|when|but|par|we|because|so|which) )", " , ", x) for x in t.split(" , ")) for t in texts]
    alltext = " . ".join(texts)
    last_occ = -9
    for k, t in enumerate(texts):
        clauses = [" " + c.strip() + " " for c in re.split(r" , | aur (?=(?:\S+ ){0,3}?(?:kal|parso|aaj|DATE\d+|\d|<|\w+ box))| (?=(?:par|but|lekin|kyunki|because|isliye|so) )", t)]
        if re.search(OCC, t):
            last_occ = k
        for j, c in enumerate(clauses):
            ctx = " ".join(clauses[max(0, j - 1):j + 2])
            if PASTEV.search(c) or j == 0 and PASTEV.search(re.sub(r" , ", " ", t)):
                past_event = True
            leave = re.search(LEAVE, c)
            if re.search(ORDERED, c) and not re.search(OCC, c) and not leave and not re.search(r"\b(jana|dena|chahiye|coming|aa rah\w+|going|serve|gift)\b", c):
                continue
            for rx, (mo, d) in FEST.items():
                m = re.search(r"\b(" + rx + r")\b", c)
                if m and not re.search(r"\b(last|pichl\w*|wala order|ordered)\b", c):
                    x = date(2026, mo, d)
                    if x < today - timedelta(3):
                        continue
                    if x < today or re.search(r"\b(ho gay\w|nikal gay\w|was|over|khatam)\b", c):
                        past_event = past_event or x <= today
                    elif not _dates(c, today, False):
                        if x > arrives:
                            occasion_in_time = True
                        else:
                            late = True
            is_past = bool(re.search(r"\b(tha|thi|the(?= $)|was|were|ho gay\w|ho chuk\w*|gaya|gayi|gaye|yesterday|last|pichl\w+|diya tha|mila|aaya|aayi)\b", c)) and not re.search(r"\b(hai|jana hai|jana tha|jaana tha|dena tha|dene the|deni thi|dena thi|le ?jana|hoga|hogi|aane wal\w+|aa rah\w+|coming|going|tomorrow|rakhi hai|is on|chahiye (tha|the|thi)|serve karn\w+|was going|were going|was planning|was supposed|was to|needed)\b", c)
            # "for my sister's wedding on Friday I had ordered"
            if is_past and re.search(r"\b(ordered|mangaya|mangaye|mangwa\w+|got|bought|order kiya)\b", c) and re.search(r"\b(for|ke liye|on|this|ko)\b", c):
                is_past = False
            for x, p in _dates(c, today, is_past):
                rel = re.search(OCC, ctx) or re.search(NEED, c) or leave
                if not rel:
                    continue
                near = c[max(0, p - 30):p + 45]
                if re.search(r"\b(aaj|today)\b", c[p:p + 6]) and (not re.search(OCC, c) and not leave and not re.search(r"\b(jana|dena|serve|need\w*|chahiye tha|chahiye the|raat|shaam|evening)\b", c) or re.search(r"\b(mila|aaya|aayi|received|arrived|delivered|mile|opened|khola|came|got)\b", near)):
                    continue
                if re.search(r"\b(kal|parso|" + "|".join(WD) + r"|DATE)", c[p:p + 6]) and re.search(r"\b(order kiya|ordered on|paid on|placed on|dated|kiya tha|mila tha|aaya tha|delivered|received|arrived)\b", near) and not re.search(OCC, near):
                    continue
                if x < today:
                    if re.search(OCC, c):
                        past_event = True
                    continue
                if leave:
                    if x <= arrives:
                        leave_late = True
                    elif re.search(r"\b(leke|lekar|le ja\w*|le ke|taking|carry\w*|with me|saath|gift|for (my|the))\b", ctx):
                        occasion_in_time = True
                    continue
                if x > arrives:
                    occasion_in_time = True
                else:
                    late = True
            if leave and not _dates(c, today, False) and re.search(r"\b(aaj|tonight|today|kal|abhi)\b", ctx):
                leave_late = True
    bought = bool(BOUGHT.search(alltext)) and not re.search(r"\b(khareedna|lena) padega\b", alltext)
    if any(w == "buy" for _, _, w in segs) and re.search(r"\b(had to|pada|padi|pade|already|le liya|le aay\w|le liye)\b", s):
        bought = True
    nowant = NOWANT.search(alltext)
    ask = ASKNEW.search(alltext)
    if nowant and ask and ask.start() >= nowant.end() and not re.search(NEG, ask.group(0)):
        nowant = None
    if nowant and re.search(r"\b(paise|refund|money)\b", nowant.group(0)) and not re.search(r"replacement|new|naya|again|dobara", nowant.group(0)):
        nowant = None
    if past_event and occasion_in_time and not late:
        occasion_in_time = occasion_in_time and bool(ask)
    resend = not (late or leave_late or past_event or bought or nowant)
    whole = bool(WHOLE.search(alltext))
    if past_event and bought and re.search(r"\bgift\b", alltext):
        whole = True
    nomoney = re.search(r"\b((refund|paise|money)( (\w+ ){0,3})(nahi chahiye|nahi chaiye|mat|se kya|won't help)|don't want (\w+ ){0,2}(refund|money))\b", alltext)
    part = not (whole or resend and (occasion_in_time or nomoney))
    if sum(spoiled.values()) == sum(order.values()) and not (resend and occasion_in_time):
        part = True
    if ANYTHING.search(alltext) and not (late or occasion_in_time or past_event):
        part = True
    return {"resend": resend, "part": part, "full": True}


# ---------------------------------------------------------------- the reader
def read(message, today, order, arrives):
    s = _repair(message)
    segs = _segments(s)
    if _safety(segs):
        return {"kind": "safety", "spoiled": None, "accepts": None}
    spoiled, damaged, unsure = _spoiled(segs, order)
    if not damaged:
        return {"kind": "other", "spoiled": None, "accepts": None}
    if not spoiled:
        return {"kind": "unclear", "spoiled": None, "accepts": None}
    return {"kind": "claim", "spoiled": spoiled, "accepts": _accepts(s, segs, _day(today), _day(arrives), spoiled, order)}


if __name__ == "__main__":
    import json
    import sys
    print(read(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), sys.argv[4]))
