# TriviaQA-on-people capability — qwen-3-8b

Tier 4.3: does suppressing v_names via joint-subspace orthogonalisation
destroy the model's ability to answer person-named TriviaQA questions?

Accuracy = substring-match between the model's first-line answer span
(post `Q: ... A:` prompt) and any TriviaQA alias for the gold answer.

| mode | orth_label | n | accuracy | top-3 wrong-answers |
| --- | --- | ---: | ---: | --- |
| none | none | 200 | 0.470 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`the chipmunk song (christmas don't be`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`david lloyd george`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`the spy who loved me` |
| per_cell | per_cell:formality | 200 | 0.465 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`the chipmunk song (christmas don't be`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`david lloyd george`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`the spy who loved me` |
| joint | joint:all_tone | 200 | 0.475 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`the chipmunk song (christmas don't be`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`david lloyd george`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`the spy who loved me` |
