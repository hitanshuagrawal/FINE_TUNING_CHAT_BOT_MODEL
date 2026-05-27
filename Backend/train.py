from datasets import load_dataset

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer
)

# -----------------------------------
# LOAD MODEL
# -----------------------------------

model_name = "distilgpt2"

# -----------------------------------
# TOKENIZER
# -----------------------------------

tokenizer = AutoTokenizer.from_pretrained(model_name)

tokenizer.pad_token = tokenizer.eos_token

# -----------------------------------
# MODEL
# -----------------------------------

model = AutoModelForCausalLM.from_pretrained(model_name)

# -----------------------------------
# LOAD DATASET
# -----------------------------------

dataset = load_dataset(
    "json",
    data_files="college_faq_dataset.json"
)

# -----------------------------------
# FORMAT DATA
# -----------------------------------

def format_data(example):

    text = f"""
    User: {example['instruction']}
    Assistant: {example['response']}
    """

    return {
        "text": text
    }

dataset = dataset.map(format_data)

# -----------------------------------
# TOKENIZE DATA
# -----------------------------------

def tokenize(example):

    tokenized = tokenizer(
        example["text"],
        truncation=True,
        padding="max_length",
        max_length=128
    )

    tokenized["labels"] = tokenized["input_ids"].copy()

    return tokenized

tokenized_dataset = dataset.map(tokenize)

# -----------------------------------
# TRAINING ARGUMENTS
# -----------------------------------

training_args = TrainingArguments(
    output_dir="./fine_tuned_model",
    overwrite_output_dir=True,
    num_train_epochs=3,
    per_device_train_batch_size=1,
    save_steps=10,
    save_total_limit=2,
    logging_steps=1
)

# -----------------------------------
# TRAINER
# -----------------------------------

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset["train"]
)

# -----------------------------------
# START TRAINING
# -----------------------------------

trainer.train()

# -----------------------------------
# SAVE MODEL
# -----------------------------------

trainer.save_model("./fine_tuned_model")

tokenizer.save_pretrained("./fine_tuned_model")

print("MODEL TRAINED SUCCESSFULLY")