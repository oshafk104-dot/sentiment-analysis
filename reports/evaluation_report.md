# IMDb Sentiment Model Evaluation

## 1. Overall Accuracy
- Accuracy: 0.9051 (90.51%)

## 2. Classification Report

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| negative | 0.9170 | 0.8901 | 0.9033 | 4940 |
| positive | 0.8940 | 0.9200 | 0.9068 | 4977 |

## 3. Macro Average
- Precision: 0.9055
- Recall: 0.9051
- F1-score: 0.9051

## 4. Confusion Matrix

| Actual / Predicted | Negative | Positive |
|---|---:|---:|
| Negative | 4397 | 543 |
| Positive | 398 | 4579 |

Confusion matrix image: `reports\confusion_matrix.png`

## 5. Five Misclassified Examples

### Example 1
- Actual: positive
- Predicted: negative
- Review: This isn't exactly a great film, but I admire the writers and director for trying something a little different. The film's main theme is fate and small, seemingly insignificant things that can greatly change the future. In some ways this reminds me o...
- Possible reason: Contrasting opinions may have created mixed sentiment.

### Example 2
- Actual: negative
- Predicted: positive
- Review: Despite being a huge fan of Fred Astaire and Ginger Rogers' movies, it wasn't until about 6 years ago that I first saw 'Follow the Fleet'. I knew all the songs from an old Astaire/Rogers record (yes, vinyl) but knew nothing of the plot.<br /><br />Un...
- Possible reason: Contrasting opinions may have created mixed sentiment.

### Example 3
- Actual: positive
- Predicted: negative
- Review: Well, well....Roeg touched a bit of a nerve there, didn't he? He was a genius while he was cataloguing his various characters' descents into psychosis for a couple of decades, but as soon as he has the bad taste to suggest that redemption (or even so...
- Possible reason: Contrasting opinions may have created mixed sentiment.

### Example 4
- Actual: negative
- Predicted: positive
- Review: OK, let me again admit that I haven't seen any other Merchant Ivory (the distributor) films. Nor have I seen more celebrated works by the director, so my capacity to discuss Before the Rains outside of analysis of the film itself is mitigated. With t...
- Possible reason: Contrasting opinions may have created mixed sentiment.

### Example 5
- Actual: positive
- Predicted: negative
- Review: I'm not here to tell you "Armored" is Kubrickian, Hitchcockian or Fellini-esquire. Nope. Referenced directors are more like Don Siegel ("Charlie Varrick") and Walter Hill ("The Warriors"). Those two helmers didn't fool around with niceties like putti...
- Possible reason: Contrasting opinions may have created mixed sentiment.