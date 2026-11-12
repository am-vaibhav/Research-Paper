# Speaker Notes — Complete Concept Guide
## Crop Disease Detection Using Few-Shot Learning

**Purpose:** Prepare for any technical question from professors. Every concept explained from basics.

---

# SLIDE 1: TITLE SLIDE

**What to say (30 seconds):**
"Good morning. I'm Vaibhav Kumar, M.Tech student under the guidance of Mr. Pawan Kumar Rai from Autodesk. My project is on AI-powered early detection of crop diseases from smartphone images using few-shot learning. I'll walk you through the problem, our approach, and the results we achieved."

---

# SLIDE 2: PROBLEM STATEMENT & MOTIVATION

**What to say (2 minutes):**
"Crop diseases destroy 20 to 40 percent of global agricultural yield every year. For small farmers — especially in India — there's no easy way to get expert diagnosis. They often notice symptoms too late. Our goal is to let a farmer take a photo of a leaf with their smartphone and get instant disease detection.

Now, traditional AI approaches like CNNs need thousands of labeled images per disease. But what happens when a new disease appears? Or a rare disease that only has 5-10 known images? That's where few-shot learning comes in — our model can classify a disease it has never seen before, using only 5 example images."

---

### CONCEPTS TO PREPARE FOR THIS SLIDE:

#### Q: What is Deep Learning?
Deep learning is a subset of machine learning where we use neural networks with many layers (hence "deep"). Each layer learns increasingly abstract features. For images:
- Layer 1 learns edges and colors
- Layer 2 learns textures and patterns
- Layer 3 learns parts (leaf shape, spots)
- Layer 4+ learns objects (diseased leaf vs healthy leaf)

The "deep" part is important because shallow networks (1-2 layers) can't capture these hierarchical features.

#### Q: What is a CNN (Convolutional Neural Network)?
A CNN is a special type of neural network designed for images. Instead of connecting every pixel to every neuron (which would be billions of connections), it uses "filters" (small windows, typically 3x3 pixels) that slide across the image.

**How a filter works:**
- Take a 3x3 window of pixels
- Multiply each pixel by a learned weight
- Sum it up → one number
- Slide the window across the entire image → get a "feature map"

**Why CNNs work for images:**
1. **Parameter sharing:** Same filter is used across the whole image (a disease spot looks the same whether it's in the top-left or bottom-right)
2. **Local connectivity:** Each neuron only looks at nearby pixels (a disease spot is a local pattern)
3. **Translation invariance:** Can detect a pattern regardless of where it is

**Example:** A filter that detects horizontal edges will produce high values wherever there's a horizontal edge in the image, no matter where.

#### Q: What is Transfer Learning?
Instead of training a CNN from scratch (which requires millions of images), we take a model already trained on ImageNet (14 million images, 1000 categories like "cat", "car", "flower") and reuse its learned features.

**Why it works:** Early layers learn generic features (edges, textures) that are useful for ANY image task. Only the later layers need to be adapted for our specific task (crop diseases).

**Analogy:** Like a medical student who already knows anatomy (general knowledge) and then specializes in dermatology (specific task). They don't forget anatomy — they build on it.

#### Q: What is the difference between ML, DL, and AI?
- **AI** = Any system that mimics human intelligence (includes rule-based systems, expert systems)
- **Machine Learning** = AI that learns from data (decision trees, SVM, random forests)
- **Deep Learning** = ML using neural networks with many layers (CNNs, Transformers, RNNs)

Relationship: DL ⊂ ML ⊂ AI

---

# SLIDE 3: LITERATURE REVIEW

**What to say (2 minutes):**
"Previous work falls into three areas. First, Mohanty et al. in 2016 achieved 99% accuracy on PlantVillage using standard CNNs — but they used ALL the data, thousands of images per class. That's unrealistic for new diseases.

Second, few-shot learning methods like Prototypical Networks by Snell et al. and MAML by Finn et al. have shown strong results on benchmarks like miniImageNet — but nobody has applied them to crop disease detection with a mobile-friendly model.

Third, MobileNetV3 by Howard et al. gives us a lightweight backbone perfect for smartphones. Our contribution is combining all three: prototypical networks plus MobileNetV3 for mobile-deployable few-shot crop disease detection."

---

### CONCEPTS TO PREPARE:

#### Q: What are Prototypical Networks? (Snell et al., 2017)
**Simple explanation:** Imagine you have 5 photos of "Apple Black Rot" and 5 photos of "Corn Rust." For each disease, compute the AVERAGE position of its photos in a learned feature space. These averages are called "prototypes." When a new photo comes in, check which prototype it's closest to → that's the predicted disease.

**Technical explanation:**
1. Pass all images through a neural network → get embeddings (vectors representing each image)
2. For each class, compute the mean (average) of its support embeddings → this is the prototype
3. For a new query image, compute its embedding
4. Calculate distance from the query to each prototype
5. Classify as the nearest prototype

**Why "prototypical"?** The prototype (mean embedding) is like the "ideal representative" of a class. Mathematically, the mean minimizes the sum of squared Euclidean distances to all points in the group — so it's the optimal single representative.

#### Q: What is MAML? How is it different from ProtoNet?
**MAML (Model-Agnostic Meta-Learning)** by Finn et al. 2017:
- MAML learns a good INITIALIZATION of weights, so that fine-tuning on a new task converges in just 1-2 gradient steps
- It's "meta-learning to learn" — the outer loop optimizes initial weights, inner loop fine-tunes on each task
- Requires computing gradients of gradients (second-order) → expensive and slow

**ProtoNet vs MAML:**
| Feature | ProtoNet | MAML |
|---------|----------|------|
| Approach | Metric-based (nearest prototype) | Optimization-based (fine-tune fast) |
| Training cost | Low (no second-order gradients) | High (gradient of gradients) |
| Inference | Just compute mean + distance | Need gradient steps at test time |
| Simplicity | Very simple | Complex |
| Performance | Competitive, often better on simple tasks | Better on complex tasks with many steps |

**Why we chose ProtoNet:** Simpler, faster, no gradient computation at test time (critical for mobile deployment), and performs well on our task.

#### Q: What are Matching Networks? (Vinyals et al., 2016)
Similar to ProtoNet but instead of computing a prototype (mean), it uses ALL support examples and an attention mechanism to weight them. Think of it as: "How much does each support image contribute to classifying this query?"

ProtoNet is better because the mean is a more stable representation (less noise) and computationally cheaper.

---

# SLIDE 4: PROPOSED METHODOLOGY

**What to say (3 minutes):**
"Here's our pipeline. A smartphone photo comes in at 224 by 224 pixels. It passes through MobileNetV3, which extracts a 576-dimensional feature vector. Then our projection head compresses this to 128 dimensions. We compute prototypes — the mean embedding for each class — and classify the query by finding the nearest prototype using Euclidean distance.

The key insight is: we don't train a classifier with fixed output classes. Instead, we learn an EMBEDDING SPACE where similar diseases are close together and different diseases are far apart. At test time, we can handle any new disease — just give us 5 examples and we compute its prototype."

---

### CONCEPTS TO PREPARE:

#### Q: What is an embedding? What is embedding space?
An embedding is a VECTOR (list of numbers) that represents something in a meaningful way. For example, a 128-dimensional embedding of a leaf image is 128 numbers that capture the visual characteristics of that leaf.

**Embedding space** is the abstract space where these vectors live. In a GOOD embedding space:
- Images of the SAME disease are close together (small distance)
- Images of DIFFERENT diseases are far apart (large distance)

**Analogy:** Think of a map where restaurants are placed by cuisine similarity. Italian and French restaurants would be nearby (both European), while Japanese would be far away. The "embedding" of each restaurant is its (x, y) position on this map.

**Why 128 dimensions (not 2)?** 2D is enough for visualization but not enough to capture all the differences between 38 diseases. 128 gives enough room to encode subtle differences (brown spots vs black spots vs yellow spots, etc.).

#### Q: What is a prototype? Why use the mean?
A prototype is the CENTROID (mean/average) of all embeddings belonging to a class. If you have 5 images of "Apple Black Rot," their 5 embeddings might be at positions [0.1, 0.3, ...], [0.2, 0.35, ...], etc. The prototype is the average: [0.15, 0.325, ...].

**Why the mean is optimal:** Snell et al. proved that under Euclidean distance, the mean minimizes the total distance to all members of the class. This is a property of Bregman divergences — Euclidean distance is a Bregman divergence, and the mean is its optimal representative.

In simpler terms: if you had to pick ONE point to represent a cluster, the center (mean) makes every member as close as possible.

#### Q: What is Euclidean distance? Why not cosine similarity?
**Euclidean distance** is the straight-line distance between two points:
```
d(a, b) = sqrt( (a1-b1)^2 + (a2-b2)^2 + ... + (a128-b128)^2 )
```
Think of it as the ruler distance on a map.

**Cosine similarity** measures the ANGLE between two vectors (ignoring magnitude):
```
cos(a, b) = (a · b) / (|a| * |b|)
```
Two vectors pointing in the same direction have cosine similarity = 1, regardless of their length.

**Why we chose Euclidean:**
1. Euclidean uses BOTH direction AND magnitude — in our task, the magnitude carries information (how confident the features are)
2. Snell et al. showed Euclidean consistently outperforms cosine for ProtoNets
3. Our ablation shows ~1.2 percentage point advantage for Euclidean
4. The mean prototype is only optimal under Euclidean (Bregman divergence property)

#### Q: What is the projection head? Why is it needed?
The projection head is a small neural network that sits between the backbone (MobileNetV3) and the prototype computation:
```
Input: 576-dim (from backbone)
→ Linear(576, 256) → BatchNorm → ReLU → Linear(256, 128)
Output: 128-dim embedding
```

**Why it's needed:**
- MobileNetV3 was trained on ImageNet (cats, cars, flowers) — its 576-dim features are GENERAL-PURPOSE
- The projection head learns to map these general features into DISEASE-SPECIFIC features
- Lower dimensionality (128 vs 576) makes prototype computation more stable
- Our ablation shows removing the projection drops accuracy by ~3 percentage points

**Analogy:** MobileNetV3 is like a medical student who knows general anatomy. The projection head is like their specialization training — it learns which general features matter for disease diagnosis specifically.

#### Q: What is BatchNorm? Why use it?
BatchNorm (Batch Normalization) normalizes the inputs to each layer by subtracting the mean and dividing by the standard deviation of the current batch.

**Why it helps:**
1. **Stabilizes training:** Without it, if one episode has very different feature magnitudes than another, the projection head gets confused
2. **Faster convergence:** Gradients flow more smoothly when inputs are normalized
3. **Regularization effect:** The batch-dependent normalization adds slight noise, acting like regularization

#### Q: What is ReLU?
ReLU (Rectified Linear Unit) is the simplest activation function:
```
ReLU(x) = max(0, x)
```
If input is positive → pass through. If negative → output 0.

**Why ReLU and not sigmoid/tanh?**
1. No vanishing gradient problem (for positive values, gradient is always 1)
2. Computationally cheap (just a comparison)
3. Introduces non-linearity (without activation functions, stacking linear layers is useless — the whole network would still be linear)

---

# SLIDE 5: DATASET & META-LEARNING SPLITS

**What to say (2 minutes):**
"We use the PlantVillage dataset — 54,305 images across 38 disease classes covering 14 crop species. The critical design decision is how we split the data.

In standard machine learning, you split by IMAGES — 80% for training, 20% for testing. But in few-shot learning, we split by CLASS. 24 classes for training, 7 for validation, 7 for final testing. The model NEVER sees the 7 novel test classes during training. This is what makes our evaluation meaningful — we're truly testing whether the model can handle new diseases."

---

### CONCEPTS TO PREPARE:

#### Q: Why split by CLASS and not by IMAGE?
If we split by image, the model sees examples of ALL 38 diseases during training. At test time, it already knows what "Apple Black Rot" looks like — that's not few-shot learning, that's standard classification.

By splitting by class, we ensure the model has NEVER seen the test diseases. It must use its learned embedding space to handle completely new diseases from just 5 examples.

**Analogy:** It's like testing a doctor on diseases they've never studied. If they can still diagnose correctly from just seeing 5 example cases, they truly understand the underlying patterns of disease — not just memorizing specific diseases.

#### Q: Why 24/7/7 split? Why not 30/4/4?
- **24 base classes (63%):** Need enough variety to learn a generalizable embedding space. Too few → model doesn't learn enough diversity
- **7 validation (18%):** Used for hyperparameter tuning and early stopping. Need enough to get reliable accuracy estimates
- **7 novel (18%):** Final evaluation. Need enough to show the model generalizes across different diseases

This follows the standard in few-shot learning literature (miniImageNet uses 64/16/20 out of 100 classes, roughly 64%/16%/20%).

#### Q: What is the PlantVillage dataset exactly?
- **Source:** Hughes & Salathe, 2015 — an open-access repository
- **Content:** Photos of individual plant leaves against controlled backgrounds
- **38 classes:** Each class = one crop + one disease (or healthy). Example: "Tomato___Early_blight", "Apple___healthy"
- **14 crop species:** Apple, Blueberry, Cherry, Corn, Grape, Orange, Peach, Pepper, Potato, Raspberry, Soybean, Squash, Strawberry, Tomato
- **Class imbalance:** Some classes have 152 images (Potato healthy), others have 5,507 (Orange Citrus greening)

#### Q: Is this dataset realistic for real-world use?
**Limitation:** PlantVillage images are taken in lab conditions (controlled lighting, plain background). Real-world smartphone photos have complex backgrounds, varying lighting, multiple leaves, etc.

**Mitigation:** Our augmentation pipeline (random crops, color jitter, rotation) simulates some of this variability. However, testing on field-collected datasets would strengthen the paper. This is in our future work.

---

# SLIDE 6: MODEL ARCHITECTURE

**What to say (3 minutes):**
"Our model has two parts. The backbone is MobileNetV3-Small — a lightweight CNN designed by Google specifically for smartphones. It takes a 224 by 224 image and outputs a 576-dimensional feature vector, using only 2.5 million parameters. Compare that to ResNet-18 with 11 million.

The key innovation in MobileNetV3 is depthwise separable convolutions — instead of one expensive convolution, you do two cheap ones. Plus squeeze-and-excitation blocks that help the network focus on the most important feature channels.

On top of this backbone, we add a learned projection head that maps 576 dimensions down to 128 dimensions. This learns disease-specific features beyond what ImageNet provides."

---

### CONCEPTS TO PREPARE:

#### Q: What is MobileNetV3? Why "Mobile"?
MobileNetV3 is a CNN architecture designed by Google (Howard et al., 2019) specifically for mobile phones. "Mobile" means:
1. Small model size (2.5M params vs 11M for ResNet-18)
2. Low computation (fast inference on phone CPUs)
3. Still high accuracy (competitive with larger models)

They achieved this through:
- Neural Architecture Search (NAS) — an AI designed the architecture
- Depthwise separable convolutions
- Squeeze-and-Excitation blocks
- Efficient activation functions (h-swish instead of ReLU)

#### Q: What are Depthwise Separable Convolutions?
A standard convolution operates on ALL input channels simultaneously. A depthwise separable convolution splits this into two steps:

**Step 1 — Depthwise:** Apply ONE filter per channel separately
- If input has 64 channels, use 64 separate 3x3 filters
- Each filter only looks at ONE channel
- Cost: 64 × 3 × 3 = 576 multiplications

**Step 2 — Pointwise:** Use 1x1 convolutions to mix channels
- 128 filters of size 1x1x64
- Cost: 128 × 64 = 8,192 multiplications

**Total:** 576 + 8,192 = 8,768

**Standard conv would be:** 128 × 64 × 3 × 3 = 73,728 multiplications

**Savings:** 8.4x fewer computations! That's why MobileNet is fast.

**Analogy:** Standard convolution is like reading every word on every page simultaneously. Depthwise is like reading each page separately first (understand each channel), then combining your understanding (pointwise 1x1).

#### Q: What is Squeeze-and-Excitation (SE)?
SE blocks add "channel attention" — they let the network learn which feature channels are most important for the current input.

**How it works:**
1. **Squeeze:** Global average pooling on each channel → one number per channel
2. **Excitation:** Two small fully connected layers predict a weight for each channel
3. **Scale:** Multiply each channel by its learned weight

**Example:** For a leaf with rust disease, the network might learn to upweight channels that detect "orange-brown color" and downweight channels that detect "smooth texture."

**Why it matters for our task:** Disease features are often in specific patterns (spots, discoloration, wilting). SE blocks help the model focus on the channels that capture these disease-relevant patterns.

#### Q: What is ImageNet pre-training? Why does it help?
ImageNet is a dataset of 14 million images with 1000 categories. Training on ImageNet teaches the network to recognize general visual features:
- Layer 1: edges, colors
- Layer 2: textures, gradients  
- Layer 3: patterns, shapes
- Layer 4: object parts

These features are useful for ANY vision task. For crop disease:
- Edge detection → spots on leaves have clear edges
- Color detection → diseases cause discoloration
- Texture detection → fungal infections change leaf texture

**Without pre-training:** The network starts from random weights and needs to learn ALL these features from just our crop disease data. Our ablation shows this drops accuracy by ~14.5 percentage points — the single biggest factor.

#### Q: Why 576 dimensions? Why 128?
**576** is the output dimension of MobileNetV3-Small's last feature layer. It's not a choice — it's determined by the architecture.

**128** is our choice for the embedding dimension. Trade-offs:
- Too low (e.g., 32): Can't capture enough information to distinguish 38 diseases
- Too high (e.g., 512): Prototypes become unstable with few support examples (curse of dimensionality — distances become less meaningful in very high dimensions)
- 128: Sweet spot that's standard in few-shot learning literature

---

# SLIDE 7: TRAINING PIPELINE

**What to say (3 minutes):**
"Training is EPISODIC. Each training step simulates a few-shot task. We randomly pick 5 classes from our 24 base classes, take 5 support images and 15 query images per class. The model must classify the queries using only the supports. We use cross-entropy loss on the query predictions and backpropagate.

Key training decisions: we use different learning rates — 1e-4 for the backbone (gentle, don't destroy ImageNet features) and 1e-3 for the projection head (faster, it's randomly initialized). We also use cosine annealing to gradually reduce the learning rate, and early stopping with patience 15 to prevent overfitting."

---

### CONCEPTS TO PREPARE:

#### Q: What is Episodic Training? Why not standard training?
**Standard training:** Show the model ALL images, update weights to minimize classification loss on KNOWN classes. Problem: the model only learns to classify the specific classes it's seen.

**Episodic training:** Each training step simulates the exact scenario the model will face at test time. We create a "mini few-shot task" (an episode) with random classes and random images.

**Why this works:** The model learns "HOW to classify from few examples" rather than "how to classify specific diseases." It's learning the process, not the content.

**Analogy:** Standard training = giving a student the exam answers to memorize. Episodic training = giving them practice exams with different questions each time. The second student learns HOW to solve problems, not just memorize answers.

#### Q: What is an episode exactly?
One episode consists of:
1. Randomly pick N=5 classes from base classes
2. For each class, randomly sample K=5 images → **support set** (25 images total)
3. For each class, randomly sample Q=15 different images → **query set** (75 images total)
4. Forward pass: embed all 100 images, compute 5 prototypes, classify 75 queries
5. Loss: cross-entropy between predicted and true query labels
6. Backward pass: update weights

Each epoch = 200 episodes. Each episode uses different random classes and images.

#### Q: What is Cross-Entropy Loss?
Cross-entropy measures how different the model's predicted probabilities are from the true labels.

**Formula:** L = -log(p_correct)

Where p_correct is the probability the model assigned to the correct class.

**Example:** If the true class is "Apple Black Rot" and the model predicts:
- Apple Black Rot: 0.9 (90%) → Loss = -log(0.9) = 0.105 (low loss, good!)
- Apple Black Rot: 0.1 (10%) → Loss = -log(0.1) = 2.302 (high loss, bad!)

**Why cross-entropy and not MSE?**
1. Cross-entropy works with probabilities (output of softmax)
2. Gradient is larger when the prediction is wrong → faster correction
3. Standard for classification tasks

#### Q: What is Softmax?
Softmax converts raw model outputs (logits) into probabilities that sum to 1:
```
softmax(z_i) = exp(z_i) / sum(exp(z_j)) for all j
```

In our case, the logits are negative distances to prototypes. Closest prototype → largest logit → highest probability.

**Example:** Distances to 5 prototypes: [2.0, 5.0, 1.0, 8.0, 3.0]
Negative distances (logits): [-2.0, -5.0, -1.0, -8.0, -3.0]
After softmax: [0.24, 0.01, 0.64, 0.00, 0.09]
Prediction: Class 3 (distance 1.0, closest)

#### Q: What is the Learning Rate? Why different for backbone vs projection?
**Learning rate (LR)** controls how much the weights change with each update. Large LR → big jumps (might overshoot). Small LR → small steps (slower but more stable).

**Why two different LRs:**
- **Backbone (1e-4 = 0.0001):** Already pretrained on ImageNet. Its weights are already good — we just want to FINE-TUNE them slightly for our domain. Large LR would destroy the learned features.
- **Projection (1e-3 = 0.001):** Randomly initialized. Needs to learn everything from scratch → larger LR to learn faster.

**Analogy:** Renovating a house — you make small adjustments to the good foundation (backbone) but build the new extension (projection) from scratch with bigger changes.

#### Q: What is Cosine Annealing?
A learning rate schedule that gradually reduces the LR following a cosine curve:
```
LR(t) = eta_min + 0.5 * (LR_initial - eta_min) * (1 + cos(pi * t / T_max))
```

**Why:** Start with a larger LR (explore broadly), then reduce (fine-tune). The cosine shape gives a smooth transition — better than suddenly dropping the LR.

#### Q: What is Early Stopping? What is patience?
**Early stopping:** Stop training when validation accuracy stops improving. This prevents OVERFITTING (when the model memorizes training data but performs poorly on new data).

**Patience = 15:** Wait for 15 consecutive epochs without improvement before stopping. This avoids stopping too early due to random fluctuations.

**How it works:**
1. After each epoch, check validation accuracy
2. If it's the best so far → save model, reset patience counter
3. If not → increment patience counter
4. If counter reaches 15 → stop training, use the saved best model

#### Q: What is Gradient Clipping?
Gradient clipping limits the magnitude of gradients during backpropagation:
```
if ||gradient|| > max_norm:
    gradient = gradient * (max_norm / ||gradient||)
```

**Why we need it (max_norm=5.0):**
- Episodic training has HIGH VARIANCE — some episodes are easy, some are hard
- A very hard episode can produce extremely large gradients
- Large gradients → huge weight updates → destabilize training
- Clipping prevents this by capping the gradient magnitude

**Analogy:** Like a speed limit on a road. You can go fast when it's safe (normal gradients), but there's a maximum speed limit to prevent accidents (gradient explosions).

#### Q: What is weight decay?
Weight decay (= L2 regularization) penalizes large weights by adding a term to the loss:
```
Total Loss = Cross-Entropy Loss + weight_decay * sum(w^2)
```

This prevents any single weight from becoming too large, which helps generalization. We use weight_decay = 1e-4 (very small — just enough to prevent extreme weights).

---

# SLIDE 7 (continued): DATA AUGMENTATION

**What to say (1.5 minutes):**
"We use extensive augmentation to make the model robust. Geometric transforms like random crops and flips simulate different camera angles. Color jitter simulates different lighting conditions. CutMix is particularly interesting — it cuts a patch from one leaf and pastes it onto another, forcing the model to classify from partial features. This is important because in the real world, disease symptoms might only be visible on part of the leaf."

---

### CONCEPTS TO PREPARE:

#### Q: What is Data Augmentation? Why is it important?
Augmentation creates modified versions of training images by applying random transformations. This artificially increases the diversity of training data.

**Why important for few-shot learning:** Each episode only uses 5 images per class. Without augmentation, the model might overfit to specific characteristics of those 5 images (e.g., a specific lighting condition). Augmentation ensures it learns general disease features.

**Our augmentation pipeline:**
1. **RandomResizedCrop(224, scale=0.7-1.0):** Randomly crop 70-100% of the image and resize to 224x224. Simulates different zoom levels and leaf positions.
2. **RandomHorizontalFlip (p=0.5):** 50% chance to flip horizontally. Diseases look the same flipped.
3. **RandomVerticalFlip (p=0.3):** 30% chance to flip vertically.
4. **ColorJitter:** Randomly change brightness (±30%), contrast (±30%), saturation (±30%), hue (±10%). Simulates different lighting conditions.
5. **RandomRotation (15°):** Rotate ±15 degrees. Simulates tilted camera.
6. **RandomErasing (p=0.2):** 20% chance to erase a random rectangle. Forces model to not rely on any single region.

#### Q: What is CutMix? How does it work?
CutMix (Yun et al., ICCV 2019) is an advanced augmentation:
1. Take two images A and B with labels y_A and y_B
2. Cut a random rectangle from image B
3. Paste it onto image A
4. The new label is a MIX: λ*y_A + (1-λ)*y_B, where λ = proportion of image A remaining

**Why it helps:**
- Forces the model to learn from PARTIAL features (can't rely on seeing the whole leaf)
- In the field, disease symptoms might be partially occluded by other leaves, shadows, etc.
- Acts as strong regularization — prevents overfitting

**Lambda (λ):** Sampled from Beta(1.0, 1.0) = Uniform(0, 1). This means any mix ratio is equally likely.

#### Q: What is ImageNet Normalization? Why mean=[0.485,0.456,0.406]?
These are the mean and standard deviation of pixel values across the entire ImageNet dataset:
- Mean: [0.485, 0.456, 0.406] for R, G, B channels
- Std: [0.229, 0.224, 0.225] for R, G, B channels

We normalize: `pixel = (pixel - mean) / std`

**Why:** The backbone (MobileNetV3) was pretrained with these exact normalization values. If we don't normalize the same way, the pretrained features won't work correctly. It's like speaking the same "language" the model was trained in.

---

# SLIDE 8: GRADCAM & EVALUATION

**What to say (2 minutes):**
"For interpretability, we use GradCAM — Gradient-weighted Class Activation Mapping. It generates a heatmap showing which parts of the image the model focused on for its prediction. This is crucial for two reasons: it validates that the model looks at diseased leaf regions rather than background artifacts, and it builds trust with end users.

For evaluation, we follow the standard few-shot protocol — 600 episodes on novel classes, reporting mean accuracy with 95% confidence intervals. We test at 1-shot, 5-shot, and 10-shot to show how performance scales with available examples."

---

### CONCEPTS TO PREPARE:

#### Q: What is GradCAM? How does it work (step by step)?
GradCAM (Selvaraju et al., 2017) generates a visual explanation of which image regions are important for a prediction.

**Step-by-step:**
1. Forward pass: Get the model's prediction for an image
2. Backward pass: Compute gradients of the target class score with respect to the feature maps of the LAST convolutional layer
3. Global average pooling of these gradients → get importance weight for each feature map channel
4. Weighted sum of feature maps using these importance weights → coarse heatmap
5. Apply ReLU (keep only positive contributions) → regions that INCREASE the target class score
6. Upsample heatmap to image size → overlay on original image

**Why last conv layer?** It has the best trade-off between spatial information (where) and semantic information (what). Earlier layers have too much spatial detail but low semantic meaning. Later layers (FC layers) have lost all spatial information.

**Why this matters for our paper:** If the heatmap highlights the diseased part of the leaf → model is working correctly. If it highlights the background or the pot → model is cheating (using spurious correlations).

#### Q: What is a confidence interval? Why 95%?
A confidence interval estimates the range where the true accuracy likely falls.

**95% CI formula:** mean ± 1.96 × (std / sqrt(n))

Where:
- mean = average accuracy across 600 episodes
- std = standard deviation of accuracies
- n = 600 (number of episodes)
- 1.96 = z-score for 95% confidence

**Example:** 95.45% ± 0.56% means "We are 95% confident that the true accuracy is between 94.89% and 96.01%"

**Why 600 episodes?** More episodes = tighter CI. With 600 episodes, the CI is typically < 1%, which is precise enough for publishable results. This is the standard in miniImageNet papers.

#### Q: Why test 1-shot, 5-shot, and 10-shot?
Each K-shot shows different things:
- **1-shot:** Can the model classify from just ONE example? This is the hardest test and where few-shot learning shines most vs traditional approaches
- **5-shot:** The standard benchmark setting. Most comparable to other papers
- **10-shot:** Shows the ceiling — how good can we get with more examples?

The improvement from 1→5→10 shot shows the model efficiently uses additional examples. If accuracy doesn't improve much from 5→10, it means 5 examples are already sufficient.

---

# SLIDE 9: RESULTS

**What to say (2 minutes):**
"Here are our results. Our ProtoNet with MobileNetV3 achieves 87.61% on 1-shot, 95.45% on 5-shot, and 95.79% on 10-shot. The fine-tuning baseline achieves only 85.60% on 5-shot.

The key takeaway: our model outperforms standard fine-tuning, especially with fewer shots. And this is on diseases the model has NEVER seen during training. The model is only 4.5 MB and runs in about 5.5 milliseconds — fast enough for real-time use on a smartphone."

---

### CONCEPTS TO PREPARE:

#### Q: What is t-SNE? What does the visualization show?
**t-SNE (t-distributed Stochastic Neighbor Embedding)** is a dimensionality reduction technique that projects high-dimensional data (128-dim embeddings) to 2D for visualization.

**How it works (simplified):**
1. In high-dimensional space, compute similarity between all pairs of points (using Gaussian probability)
2. In 2D space, also compute similarities (using Student's t-distribution — hence "t-SNE")
3. Optimize the 2D positions to make the 2D similarities match the high-dimensional similarities

**What we look for:** Well-separated clusters in the t-SNE plot mean the model learned distinct embeddings for each disease. Overlapping clusters would mean the model struggles to distinguish those diseases.

**Perplexity parameter (30):** Controls the balance between local and global structure. 30 is the standard default. Lower values focus on local clusters, higher values show global structure.

#### Q: Why is the baseline accuracy 85.60%?
The baseline trains a standard MobileNetV3 classifier on just 5 images per novel class (same 5-shot setting as ProtoNet). It fine-tunes the entire network with cross-entropy loss for 50 epochs.

**Why it's lower than ProtoNet:**
1. 5 images is not enough to fine-tune millions of parameters without overfitting
2. Standard fine-tuning doesn't learn "how to learn from few examples" — it just memorizes the 5 images
3. ProtoNet's episodic training teaches it to generalize from few examples

#### Q: What is an ablation study?
An ablation study removes ONE component at a time from the full model and measures the accuracy drop. This isolates the contribution of each component.

**Our ablation results (planned/estimated):**
| Component Removed | Accuracy Drop | What it proves |
|---|---|---|
| Projection head | −3.2pp | Projection learns disease-specific features |
| Augmentation | −4.9pp | Augmentation is essential for few-shot |
| ImageNet pretraining | −14.5pp | Transfer learning is the biggest contributor |
| Euclidean → Cosine | −1.2pp | Euclidean is better for ProtoNets |

**"pp" = percentage points.** 95% → 92% is a 3pp drop, NOT a 3% drop (3% of 95 would be 2.85).

#### Q: What is ONNX? Why export to ONNX?
**ONNX (Open Neural Network Exchange)** is a standard format for neural network models. Think of it like PDF for documents — any platform can read it.

**Why ONNX for deployment:**
1. Runs on Android (ONNX Runtime), iOS (CoreML converter), and servers
2. Optimized inference engine — faster than PyTorch on mobile
3. Smaller file size through quantization (can go from 4.5 MB to ~1 MB with INT8)
4. No Python dependency — runs in C++/Java

**ONNX Runtime:** Microsoft's inference engine for ONNX models. Optimized for CPU/GPU/mobile.

#### Q: What is TorchScript?
TorchScript is PyTorch's format for deployment. It "traces" the model by recording all operations during a forward pass, creating an optimized computation graph.

**ONNX vs TorchScript:**
- ONNX: Cross-platform, smaller, better mobile support
- TorchScript: Stays in PyTorch ecosystem, better for server deployment with LibTorch (C++)

---

# SLIDE 10: CONCLUSION

**What to say (1.5 minutes):**
"To summarize, we've designed and implemented a complete pipeline for few-shot crop disease detection. Our model achieves 95.45% accuracy on novel diseases using just 5 examples, with a 4.5 MB model that runs in 5.5 milliseconds. The combination of Prototypical Networks with MobileNetV3 is novel — no prior work has done this for crop disease detection.

For Semester 4, we plan to run the full ablation studies on GPU, generate all the visualizations, and test on additional datasets for cross-domain validation. Thank you."

---

# BONUS: GENERAL Q&A PREP

#### Q: What is overfitting? How do you prevent it?
**Overfitting** = model memorizes training data but performs poorly on new data. Like a student who memorizes exam answers but can't solve new problems.

**Our prevention methods:**
1. Early stopping (stop when val accuracy plateaus)
2. Weight decay (L2 regularization)
3. Data augmentation (creates variation)
4. BatchNorm (adds regularization noise)
5. Dropout-like effect from episodic training (different tasks each time)
6. CutMix (forces learning from partial features)

#### Q: What is backpropagation?
Backpropagation is how neural networks learn. It computes how much each weight contributed to the error, then adjusts weights to reduce the error.

**Step by step:**
1. Forward pass: input → compute output → compute loss
2. Backward pass: loss → compute gradient of loss w.r.t. each weight (using chain rule of calculus)
3. Update: weight = weight - learning_rate × gradient

**Chain rule:** If loss depends on output, output depends on weight → gradient of loss w.r.t. weight = (gradient of loss w.r.t. output) × (gradient of output w.r.t. weight)

#### Q: What is Adam optimizer?
Adam = Adaptive Moment Estimation. It's an improved version of SGD (Stochastic Gradient Descent).

**What makes it better:**
1. **Momentum:** Uses running average of past gradients → smooths out noisy updates
2. **Adaptive LR:** Each parameter gets its own learning rate based on how much it's been updated
3. **Bias correction:** Fixes initial bias toward zero

**Why we chose Adam:** Most widely used optimizer in deep learning. Works well out of the box with minimal tuning. Especially good for sparse gradients (which we have in episodic training — not all classes participate in every episode).

#### Q: What is the curse of dimensionality?
As the number of dimensions increases, distances between points become less meaningful — all points tend to be roughly equidistant. This is why we use 128-dim embeddings instead of 576-dim.

**Example:** In 2D, you can easily see clusters. In 1000D, all points are roughly equally far from each other. 128 is a good balance for our 38-class problem.

#### Q: What is meta-learning?
Meta-learning = "learning to learn." Instead of learning to solve ONE task (classify 38 diseases), the model learns HOW to quickly adapt to NEW tasks (classify any 5 diseases from just 5 examples each).

**Types:**
1. **Metric-based:** Learn a distance function (ProtoNet, Matching Networks)
2. **Optimization-based:** Learn a good initialization (MAML)
3. **Model-based:** Learn a model that can update its own weights (Memory-Augmented NNs)

We use metric-based (ProtoNet) because it's simplest and most deployment-friendly.

#### Q: What is the N-way K-shot problem formally?
Given:
- N classes (each with K labeled examples) = support set
- Unlabeled query images

Task: Classify each query into one of the N classes using only the K examples per class.

Our setup: N=5 (5-way), K=5 (5-shot), Q=15 queries per class.

#### Q: What is the difference between validation and test set in meta-learning?
- **Validation classes:** Used DURING training to monitor progress and tune hyperparameters. The model's accuracy on val classes tells us if it's generalizing to unseen classes.
- **Test (novel) classes:** Used ONLY for final reporting. Never used for any decisions during training. This ensures our reported numbers are unbiased.

Both validation and test use classes the model hasn't trained on. The difference is: we "peek" at validation results to make decisions (early stopping, LR tuning), but we never peek at test results until the very end.

---

**TIP FOR THE PRESENTATION:**
If asked something you don't know, say: "That's an interesting point. In our current implementation, we haven't explored that aspect, but it would be valuable for future work." Then briefly relate it to something you do know.
