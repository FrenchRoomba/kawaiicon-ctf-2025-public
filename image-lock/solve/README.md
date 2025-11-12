The intended solution to this problem is to exploit the information provided - the degree of similarity. As the target is slightly out of domain, hopefully nobody accidentally looks close enough to trigger it.

Simply by adding noise to an image, and determining whether it brings us closer or further away from our goal, we can hill-climb towards an acceptable
solution. As this is a very highly dimentional space, local maxima are rare, and hill climbing is likely to be a successful strategy.

The target face does not need to be known, and is in fact not achieved by the random walk. The attack simply constructs adversarial noise that happens to move us in to the vicinity of the target embedding.

Success is significantly easier to achieve if the original input represents a valid face. I believe this is because it begins with more of the network functioning as intended rather than malfunctioning, resulting in outputs varying substantially with inputs.
