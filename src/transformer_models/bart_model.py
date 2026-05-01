from transformers import BartTokenizer, BartForConditionalGeneration
import torch


class BARTSummarizer:
    """Abstractive summarizer using facebook/bart-large-cnn.

    Key generation parameters tuned for medical text:
      - min_length: prevents the model from producing a near-copy of
        short inputs by forcing it to generate at least this many tokens.
      - length_penalty: values > 1.0 encourage longer, more detailed
        summaries; values < 1.0 favour brevity.
      - no_repeat_ngram_size: blocks verbatim n-gram repetition from
        the source, which is the main reason the old output looked
        like a truncated copy.
    """

    def __init__(self, model_name="facebook/bart-large-cnn"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.tokenizer = BartTokenizer.from_pretrained(model_name)
        self.model = BartForConditionalGeneration.from_pretrained(model_name).to(self.device)

    def summarize(self, text, max_length=150, min_length=40):
        """Generate an abstractive summary of *text*.

        Args:
            text: raw medical report / clinical note.
            max_length: upper token limit for the summary.
            min_length: lower token limit — forces the decoder to
                        produce a genuine summary rather than echoing
                        the input.
        """
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            max_length=1024,
            truncation=True
        ).to(self.device)

        summary_ids = self.model.generate(
            inputs["input_ids"],
            num_beams=4,
            max_length=max_length,
            min_length=min_length,
            length_penalty=2.0,           # encourage a fuller summary
            no_repeat_ngram_size=3,        # prevent copying 3-grams from input
            early_stopping=True
        )

        return self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)