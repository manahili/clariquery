from sklearn.metrics import classification_report, f1_score

from nlp import Parser, load

model = Parser()
x, y = load("test.txt")
pred = [model.predict(t)[0] for t in x]
print(classification_report(y, pred, zero_division=0))
print("Ambiguity detection F1:",
      round(f1_score([l.endswith("_ambig") for l in y], [l.endswith("_ambig") for l in pred]), 3))
print("\nGhalatiyan (error analysis):")
for t, a, b in zip(x, y, pred):
    if a != b:
        print(f"  {t!r}: asal={a}, model={b}")
