# ClariQuery: Ambiguity-Aware Roman Urdu Text-to-SQL Assistant

## Chalane ka tareeqa
    pip install -r requirements.txt
    streamlit run app.py
    python evaluate.py

## Kaam kaise karta hai
1. Character n-gram TF-IDF (spelling farq bardasht karta hai).
2. Logistic Regression intent pehchanta hai, mubham sawal bhi.
3. Rules se muddat (aaj, is mahine) aur top-N nikalte hain.
4. SQL template banta hai aur read-only database pe chalta hai.
5. Mubham sawal pe system pehle wazahat maangta hai.

## Viva ke sawal
- Char n-gram kyun? "zyada" aur "ziada" ke tukre milte julte hain.
- Template SQL kyun? Ghalat ya khatarnak query nahi banti, lekin sirf maloom qisam ke sawal chalte hain.

## Hadein aur agla kaam
- Sirf customer, product, total sale aur low stock ke sawal.
- Test set chhota hai aur training wale hi lekhak ka hai, is liye score zyada acha lag sakta hai.
  Classmates se 100+ sawal likhwa kar test.txt mein daalein.
- Agla step: XLM-R classifier aur LLM se SQL, phir teeno ka muqabla.
- Database dobara banana ho (naye din ke liye) to shop.db delete karein.
