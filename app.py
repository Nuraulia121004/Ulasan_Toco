import re
import os
import csv
import nltk
import pickle
import mysql.connector
from datetime import datetime
from nltk.corpus import stopwords
from flask import redirect, url_for, session
from nltk.tokenize import word_tokenize
from flask import Flask, render_template, request
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

app = Flask(__name__)
app.secret_key = "ulasan-toco-secret"

try:
    with open('model/svm.pkl', 'rb') as model_file:
        svm_model = pickle.load(model_file)
    with open('model/tfidf_vectorizer.pkl', 'rb') as vectorizer_file:
        tfidf_vectorizer = pickle.load(vectorizer_file)
    print("✅ Model dan Vectorizer berhasil dimuat.")
except FileNotFoundError:
    print("❌ ERROR: File model/vectorizer tidak ditemukan.")
    svm_model = None
    tfidf_vectorizer = None
except Exception as e:
    print(f"❌ ERROR saat memuat model: {e}")
    svm_model = None
    tfidf_vectorizer = None

factory = StemmerFactory()
stemmer = factory.create_stemmer()

try:
    list_stopwords = set(stopwords.words('indonesian'))
except LookupError:
    nltk.download('stopwords')
    nltk.download('punkt')
    list_stopwords = set(stopwords.words('indonesian'))

normalisasi_map = {
    'tdk':'tidak','tak':'tidak','ga':'tidak','gk':'tidak','gak':'tidak','nggak':'tidak','ngga':'tidak','enggak':'tidak','ndak':'tidak','tdak':'tidak','ngk':'tidak',
'bgus':'bagus','bgs':'bagus','bngus':'bagus','bgaus':'bagus','baguuss':'bagus','mantap':'bagus','mantul':'bagus','jos':'bagus','sip':'bagus','sippp':'bagus',
'ok':'baik','oke':'baik','okeh':'baik','okey':'baik','good':'baik','gud':'baik','nice':'baik','recommended':'direkomendasikan','rekomen':'direkomendasikan',
'jelek':'buruk','jele':'buruk','burik':'buruk','ampas':'buruk','parah':'buruk','parahh':'buruk','zonk':'buruk','payah':'buruk','kacau':'buruk',
'bgt':'banget','bangettt':'banget','bngt':'banget','bgtt':'banget','parahbanget':'banget','gila':'banget','apk':'aplikasi','apps':'aplikasi','app':'aplikasi','aplikasinya':'aplikasi','sistemnya':'sistem','platform':'sistem',
'eror':'error','errornya':'error','errorr':'error','bug':'error','bugnya':'error','ngebug':'error','crash':'error','forceclose':'error','lag':'lambat','ngelag':'lambat','laggy':'lambat','lemot':'lambat','lelet':'lambat','lambreta':'lambat','slow':'lambat','delay':'lambat',
'cepet':'cepat','cpt':'cepat','cepettt':'cepat','satset':'cepat','dipake':'digunakan','dipakai':'digunakan','kepake':'digunakan','pake':'gunakan','pakai':'gunakan','make':'gunakan',
'bisa':'dapat','gabisa':'tidak dapat','gabis':'tidak dapat','ga bisa':'tidak dapat','nggakbisa':'tidak dapat','errorpas':'tidak dapat','gue':'saya','gw':'saya','aku':'saya','ane':'saya','saya':'saya',
'lu':'kamu','loe':'kamu','elo':'kamu','kamu':'kamu','seneng':'senang','senenggg':'senang','senanggg':'senang','happy':'senang',
'suka':'puas','sukaa':'puas','puass':'puas','puasbanget':'puas','kecewa':'kecewa','nyesel':'kecewa',
'keren':'keren','kereen':'keren','kren':'keren','kerenpisan':'keren','cool':'keren',
'updet':'pembaruan','update':'pembaruan','updte':'pembaruan','patch':'pembaruan',
'udh':'sudah','udah':'sudah','sdh':'sudah','blm':'belum','belom':'belum','beluum':'belum',
'aja':'saja','doang':'saja','tok':'saja','trs':'terus','trus':'terus','lanjut':'terus',
'makasih':'terima kasih','makasi':'terima kasih','mksh':'terima kasih','thanks':'terima kasih','thx':'terima kasih','tq':'terima kasih',
'cs':'layanan pelanggan','customerservice':'layanan pelanggan','helpdesk':'layanan pelanggan',
'respon':'respons','responnya':'respons','response':'respons','fastrespon':'respons cepat',
'login':'masuk','loginya':'masuk','logout':'keluar','signout':'keluar','signin':'masuk',
'akun':'akun','account':'akun','akunnya':'akun',
'fitur':'fitur','fiturnya':'fitur','featurenya':'fitur','menu':'fitur',
'download':'unduh','donlot':'unduh','downloadnya':'unduh','upload':'unggah','uplod':'unggah',
'data2':'data','datanya':'data','datas':'data',
'notif':'notifikasi','notifikasi':'notifikasi',
'iklan':'iklan','ads':'iklan','iklannya':'iklan',
'bayar':'bayar','pembayaran':'bayar','payment':'bayar','paid':'bayar',
'gratis':'gratis','free':'gratis',
'mahal':'mahal','murah':'murah','murmer':'murah',
'loading':'memuat','loadinglama':'memuat','stuck':'terhenti',
'errorlogin':'error','gabukalogin':'tidak dapat masuk'
}

def clean_text(text):
    text = text.lower() #- Case folding untuk mengubah huruf kecil
    text = re.sub(r'http\S+|www\S+|https\S+', '', text)
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'user|mention|retweet', '', text)
    text = re.sub(r'ðŸ\w+|ï\w+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text
# Fungsi normalisasi: mengganti kata singkatan sesuai normalisasi_map
def normalize_text(text):
    words = text.split()
    normalized = [normalisasi_map.get(word, word) for word in words]
    return ' '.join(normalized)

# Fungsi stopword removal: menghapus kata umum Bahasa Indonesia
def remove_stopwords(text):
    words = word_tokenize(text)
    words = [word for word in words if word not in list_stopwords]
    return ' '.join(words)

# Fungsi stemming: mengubah kata ke bentuk dasar
def stem_text(text):
    return stemmer.stem(text)

# Pipeline preprocessing lengkap: clean → normalisasi → stopword → stemming
def preprocess_text(text):
    text = clean_text(text)
    text = normalize_text(text)
    text = remove_stopwords(text)
    text = stem_text(text)
    return text

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="ulasan_toco"
    )

def save_result_to_db(text, sentiment):
    try:
        db = get_db()
        cursor = db.cursor()
        sql = "INSERT INTO result (text, sentiment) VALUES (%s, %s)"
        cursor.execute(sql, (text, sentiment))
        db.commit()
        cursor.close()
        db.close()
        print("✔ Data berhasil disimpan ke database.")
    except Exception as e:
        print("❌ Gagal menyimpan ke database:", e)

def predict_sentiment(text):
    if svm_model is None or tfidf_vectorizer is None:
        return "Model Tidak Tersedia", "bg-red-200 border-red-400 text-red-800", "N/A"

    processed_text = preprocess_text(text)

    if not processed_text.strip():
        return (
            "Teks terlalu pendek atau tidak bermakna.",
            "bg-yellow-200 border-yellow-400 text-yellow-800",
            processed_text
        )

    text_vectorized = tfidf_vectorizer.transform([processed_text])
    prediction = svm_model.predict(text_vectorized)[0]

    if prediction == 'positif':
        sentiment_text = "POSITIF"
        css_class = "bg-green-100 border-green-400 text-green-800"
    elif prediction == 'negatif':
        sentiment_text = "NEGATIF"
        css_class = "bg-red-100 border-red-400 text-red-800"
    else:
        sentiment_text = f"Hasil: {prediction}"
        css_class = "bg-gray-100 border-gray-400 text-gray-800"

    return sentiment_text, css_class, processed_text

def get_comment_trend():
    import csv
    from datetime import datetime
    from collections import defaultdict

    file_path = "docs/3000.csv"
    date_count = defaultdict(int)

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                at_value = row["at"]
                try:
                    dt = datetime.strptime(at_value, "%Y-%m-%d %H:%M:%S").date()
                    date_count[str(dt)] += 1
                except:
                    pass

        sorted_dates = sorted(date_count.items(), key=lambda x: x[0])

        labels = [d[0] for d in sorted_dates]
        counts = [d[1] for d in sorted_dates]

        return labels, counts

    except Exception as e:
        print("CSV Error:", e)
        return [], []

@app.route("/", methods=["GET", "POST"])
def index():
    # ✅ ambil hasil dari session (hanya sekali tampil)
    text_input = session.pop("text_input", None)
    sentiment_result = session.pop("sentiment_result", None)
    result_class = session.pop("result_class", None)
    processed_text = session.pop("processed_text", None)

    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT sentiment, COUNT(*) AS total FROM result GROUP BY sentiment")
        counts = cursor.fetchall()

        positif = next((x["total"] for x in counts if x["sentiment"] == "positif"), 0)
        negatif = next((x["total"] for x in counts if x["sentiment"] == "negatif"), 0)

        cursor.close()
        db.close()
    except:
        positif = 0
        negatif = 0

    if request.method == "POST":
        form_text = request.form.get("user_text")
        if form_text:
            sr, rc, pt = predict_sentiment(form_text)

            if sr in ["POSITIF", "NEGATIF"]:
                # ✅ simpan ke DB sekali saja (saat POST)
                save_result_to_db(form_text, sr.lower())

            # ✅ simpan hasil ke session agar tetap tampil setelah redirect
            session["text_input"] = form_text
            session["sentiment_result"] = sr
            session["result_class"] = rc
            session["processed_text"] = pt

        # ✅ redirect supaya refresh tidak resubmit (popup hilang + tidak insert ulang)
        return redirect(url_for("index"))

    return render_template(
        "index.html",
        text_input=text_input,
        sentiment_result=sentiment_result,
        result_class=result_class,
        processed_text=processed_text,
        positif=positif,
        negatif=negatif
    )

@app.route("/grafik")
def grafik():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT sentiment, COUNT(*) AS total FROM result GROUP BY sentiment")
        counts = cursor.fetchall()

        positif = next((x["total"] for x in counts if x["sentiment"] == "positif"), 0)
        negatif = next((x["total"] for x in counts if x["sentiment"] == "negatif"), 0)

        cursor.execute("SELECT id, sentiment FROM result ORDER BY id ASC")
        timeline = cursor.fetchall()

        cursor.close()
        db.close()

        labels, comment_counts = get_comment_trend()

        return render_template(
            "grafik.html",
            positif=positif,
            negatif=negatif,
            timeline=timeline,
            labels=labels,
            comment_counts=comment_counts
        )
    except Exception as e:
        return f"Database Error: {e}"

@app.route("/upload-csv", methods=["POST"])
def upload_csv():
    file = request.files.get("csv_file")

    if not file or not file.filename.endswith(".csv"):
        return "File tidak valid", 400

    save_path = os.path.join("docs", "uploaded.csv")
    file.save(save_path)

    return redirect(url_for("grafik"))

def get_comment_trend():
    from datetime import datetime
    from collections import defaultdict
    import os
    import csv

    file_path = "docs/uploaded.csv" if os.path.exists("docs/uploaded.csv") else "docs/3000.csv"
    date_count = defaultdict(int)

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                try:
                    dt = datetime.strptime(row["at"], "%Y-%m-%d %H:%M:%S").date()
                    date_count[str(dt)] += 1
                except:
                    pass

        sorted_dates = sorted(date_count.items())

        labels = [d[0] for d in sorted_dates]
        counts = [d[1] for d in sorted_dates]

        return labels, counts

    except Exception as e:
        print("CSV Error:", e)
        return [], []

if __name__ == "__main__":
    app.run(debug=True)