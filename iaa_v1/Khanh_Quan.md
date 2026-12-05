# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export\team_clip05_N4_R2_Khanh.xml`
- Annotator B: `cvat_export\team_clip05_N4_R2_Quan.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=319 B=392 matched=263
Precision=0.671 Recall=0.824 F1=0.740
Per-class:
  drivable: A=50 B=50 TP=50 P=1.000 R=1.000 F1=1.000
  lane: A=41 B=59 TP=11 P=0.186 R=0.268 F1=0.220
  traffic_light: A=60 B=54 TP=48 P=0.889 R=0.800 F1=0.842
  traffic_sign: A=168 B=229 TP=154 P=0.672 R=0.917 F1=0.776
Attribute Cohen's kappa:
  area_type: undefined
  color: 0.827
  facing: 0.498
  group: 0.428
  kind: undefined
  position: 1.000
  style: 1.000
  type: undefined
Mean polyline deviation: 2.67 px
ID mapping disagreements (proxy): 0
Attribute transitions (unverified flicker proxy): 8
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
