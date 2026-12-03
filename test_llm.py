from llm import summarize, ask
sample = "कार्यालय परिपत्र दिनांक 10/09/2026। सभी कर्मचारी 15 सितंबर तक अपना उपस्थिति विवरण जमा करें।"
print(summarize(sample))
print(ask(sample, "अंतिम तिथि क्या है?"))