import re
import joblib

MODEL_PATH = "model/expense_model.joblib"
model = joblib.load(MODEL_PATH)

def preprocess(text):
    text = str(text).lower()
    text = re.sub(r"\d+", " num ", text)      # numbers ko ek common token banao
    text = re.sub(r"[^a-z\s]", " ", text)     # punctuation hatao
    return re.sub(r"\s+", " ", text).strip()  # extra spaces hatao


def predict_category(sentence: str) -> str:
    return model.predict([preprocess(sentence)])[0]

if __name__ == "__main__":
    print(predict_category("Swiggy se biryani mangwayi 350 ki"))
    print(predict_category("Ola se office gayi"))
