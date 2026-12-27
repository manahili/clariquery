# ClariQuery

**Ambiguity-aware Roman Urdu text-to-SQL assistant.** Ask questions about a shop database in Roman Urdu. When a question can mean more than one thing, ClariQuery asks you to clarify instead of guessing.

## Example

> **You:** sab se acha customer kon hai
> **ClariQuery:** What do you mean: highest spending, or most visits?
> **You:** Highest spending
> **ClariQuery:** shows the answer, the time period and the SQL it ran

(The app’s own messages are in Roman Urdu.)

## Features

- Understands Roman Urdu questions with varied spellings
- Detects ambiguous questions and asks for clarification
- Extracts time periods (today, this month, last year) and top-N values
- Generates SQL from fixed templates and runs it on a read-only database
- Shows results as tables and charts

## How it works

```
Question -> Normalization -> Character n-gram TF-IDF -> Logistic Regression
         -> Ambiguity check -> Slot extraction -> SQL template -> SQLite -> Result
```

## Tech stack

Python, scikit-learn, pandas, SQLite, Streamlit

## Getting started

```bash
git clone https://github.com/manahili/clariquery.git
cd clariquery
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The sample database is created automatically on the first run.

## Questions you can try

| Question | Meaning |
|---|---|
| `aaj ki total sale kitni hai` | Total sales today |
| `top 3 cheezein quantity ke hisab se` | Top 3 products by quantity |
| `is mahine sab se acha customer kon hai` | Best customer this month (asks to clarify) |
| `kya stock khatam ho raha hai` | Low stock items |

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface and clarification dialogue |
| `nlp.py` | Intent classification, slot extraction and SQL |
| `db.py` | Creates the sample database |
| `evaluate.py` | Metrics and error analysis |
| `train.txt`, `test.txt` | Labeled Roman Urdu questions |

## Results

Run `python evaluate.py` to reproduce.

| Metric | Score |
|---|---|
| Intent accuracy (27 test questions) | 89% |
| Macro F1 | 0.87 |
| Ambiguity detection F1 | 0.86 |

The test set is small and was written alongside the training data, so real-world performance is likely to be lower.

## Limitations

- Supports only customer, product, total sales and low stock questions
- Uses a small hand-written dataset and synthetic shop data
- No conversation memory and no Urdu script support

## Future work

- Collect questions from real users
- Compare with a multilingual transformer such as XLM-R
- Free-form SQL generation using a large language model
- Voice input

## Author

[@manahili](https://github.com/manahili), BS Artificial Intelligence, NLP course project
