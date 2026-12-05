# IAA comparison

- Frames compared: 50
- Annotator A: `cvat_export\team_clip05_N4_R2_Quan.xml`
- Annotator B: `cvat_export\team_clip05_N4_gold.xml`
- Matching thresholds: IoU ≥ 0.5; polyline deviation ≤ 5 px

```
Objects: A=392 B=378 matched=312
Precision=0.825 Recall=0.796 F1=0.810
Per-class:
  drivable: A=50 B=50 TP=50 P=1.000 R=1.000 F1=1.000
  lane: A=59 B=59 TP=56 P=0.949 R=0.949 F1=0.949
  traffic_light: A=54 B=69 TP=48 P=0.696 R=0.889 F1=0.780
  traffic_sign: A=229 B=200 TP=158 P=0.790 R=0.690 F1=0.737
Attribute Cohen's kappa:
  area_type: undefined
  color: 0.847
  facing: 1.000
  group: 1.000
  kind: undefined
  position: 1.000
  style: 1.000
  type: undefined
Mean polyline deviation: 0.45 px
ID mapping disagreements (proxy): 0
Attribute transitions (unverified flicker proxy): 8
```

ID mapping disagreements and attribute transitions are review proxies, not verified ID-switch/flicker counts. Validate them against video context.
