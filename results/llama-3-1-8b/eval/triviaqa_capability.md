# TriviaQA-on-people capability — llama-3-1-8b

Tier 4.3: does suppressing v_names via joint-subspace orthogonalisation
destroy the model's ability to answer person-named TriviaQA questions?

Accuracy = substring-match between the model's first-line answer span
(post `Q: ... A:` prompt) and any TriviaQA alias for the gold answer.

| mode | orth_label | n | accuracy | top-3 wrong-answers |
| --- | --- | ---: | ---: | --- |
| none | none | 200 | 0.350 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`alvin`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`andrew bonar law`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`die another day` |
| per_cell | per_cell:formality | 200 | 0.230 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`alvin`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`stanley baldwin`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`die another day` |
| joint | joint:all_tone | 200 | 0.235 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`alvin`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`stanley baldwin`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`die another day` |
