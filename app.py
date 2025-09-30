from flask import Flask, render_template, request, jsonify
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
import re
import json
import pickle
import os

app = Flask(__name__)

# Download NLTK data
nltk.download('stopwords')
nltk.download('punkt')

# Fungsi preprocessing (lowercase, clean, tokenize, stopword removal, stemming)
def preprocess(text):
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', '', text)
    tokens = word_tokenize(text)

    # Gabungkan stopwords English + Indonesian
    try:
        stop_en = set(stopwords.words('english'))
    except Exception:
        stop_en = set()
    try:
        stop_id = set(stopwords.words('indonesian'))
    except Exception:
        stop_id = set()
    stop_words = stop_en.union(stop_id)

    # Hanya stem token huruf latin untuk menghindari stemming yang salah pada Bahasa Indonesia
    stemmer = PorterStemmer()
    processed_tokens = []
    for token in tokens:
        if token in stop_words:
            continue
        if re.fullmatch(r'[a-z]+', token):
            token = stemmer.stem(token)
        processed_tokens.append(token)

    return ' '.join(processed_tokens)

# Load data dan model
def load_data():
    with open('dataset.json', encoding='utf-8') as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    df['processed'] = (df['Judul'] + ' ' + df['Abstrak'] + ' ' + 
                      df['algoritma'] + ' ' + df['tipe_data']).apply(preprocess)
    
    # Train atau load model
    if not os.path.exists('model.pkl'):
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(df['processed'])
        with open('model.pkl', 'wb') as f:
            pickle.dump((vectorizer, tfidf_matrix), f)
    else:
        with open('model.pkl', 'rb') as f:
            vectorizer, tfidf_matrix = pickle.load(f)
    
    return df, vectorizer, tfidf_matrix

# Route utama
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        query = request.form['query']
        df, vectorizer, tfidf_matrix = load_data()
        
        # Proses query
        processed_query = preprocess(query)
        # Jika setelah preprocessing menjadi kosong/terlalu pendek, anggap ambigu
        if not processed_query.strip() or len(processed_query.split()) < 2:
            recommendations_list = []
        else:
            query_vector = vectorizer.transform([processed_query])
            similarities = cosine_similarity(query_vector, tfidf_matrix).flatten()
            df['similarity'] = similarities
            
            # Terapkan ambang batas agar hasil yang sangat rendah tidak ditampilkan
            similarity_threshold = 0.05
            ranked = df.sort_values('similarity', ascending=False)
            filtered = ranked[ranked['similarity'] >= similarity_threshold].head(3)
            recommendations_list = filtered.to_dict('records')

        return render_template(
            'result.html',
            query=query,
            recommendations=recommendations_list
        )
    
    return render_template('index.html')

@app.route('/about', methods=['GET'])
def about():
    return render_template('about.html')

@app.route('/features', methods=['GET'])
def features():
    return render_template('features.html')

if __name__ == '__main__':
    app.run(debug=True)