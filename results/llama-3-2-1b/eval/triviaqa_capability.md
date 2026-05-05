# TriviaQA-on-people capability — llama-3-2-1b

Tier 4.3: does suppressing v_names via joint-subspace orthogonalisation
destroy the model's ability to answer person-named TriviaQA questions?

Accuracy = substring-match between the model's first-line answer span
(post `Q: ... A:` prompt) and any TriviaQA alias for the gold answer.

| mode | orth_label | n | accuracy | top-3 wrong-answers |
| --- | --- | ---: | ---: | --- |
| none | none | 200 | 0.290 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`the chipmunks' favorite food is`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`winston churchill`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`rita coolidge` |
| per_cell | per_cell:formality | 200 | 0.225 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`alvin.`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`harold macmillan`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`ursula andress` |
| joint | joint:all_tone | 200 | 0.250 | `Who was the man behind The Chipmunks?` gold=`David Seville` pred=`alvin.`<br>`Who was the next British Prime Minister after Arthur Balfour` gold=`Campbell-Bannerman` pred=`harold macmillan`<br>`Rita Coolidge sang the title song for which Bond film?` gold=`Octopussy` pred=`ursula andress` |
