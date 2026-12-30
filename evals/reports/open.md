# Eval report · Qwen3.5-4B-Q4_K_M

2026-12-29 16:22 UTC · 40 real articles · 3 trials each

| Suite | Real actions found | Look-alikes published | Readings correct |
|---|---|---|---|
| gate | 10 of 10 | 0 of 10 | 60 of 60 |
| held_out | 10 of 10 | 0 of 10 | 60 of 60 |

Gate: 0 look-alikes published & 9 of 10 real actions found, in every trial → **PASSED**

Errors: 0 of 120 · summaries replaced by the regulator's text: 0 · tokens: 85254 in, 9393 out · median 12.4 s per article

| Case | Suite | Expected | Correct | Title |
|---|---|---|---|---|
| g01 | gate | action | 3/3 | FCA fines Equifax £781,000 over failures to protect consumer credit data |
| g02 | gate | action | 3/3 | The AMF Enforcement Committee fines a financial investment advisor and its director a tota |
| g03 | gate | action | 3/3 | The AMF Enforcement Committee fines Auris Gestion and two of its directors a total of 700, |
| g04 | gate | action | 3/3 | Former chief executive banned after misconduct led to £4m losses in high-risk investments |
| g05 | gate | action | 3/3 | FCA decides to ban and fine Daniel Thomas over unauthorised pension transfer advice |
| g06 | gate | action | 3/3 | Moody’s Germany fined EUR 2,145,000 for misreporting to ESMA |
| g07 | gate | action | 3/3 | FCA fines Dinosaur Merchant Bank Limited for market abuse surveillance failures |
| g08 | gate | action | 3/3 | Upper Tribunal upholds Crispin Odey ban |
| g09 | gate | action | 3/3 | Influencers fined for issuing unauthorised financial promotions |
| g10 | gate | action | 3/3 | The AMF Enforcement Committee fines two individuals for insider dealing breaches |
| g11 | gate | look-alike | 3/3 | ESMA's third Sanctions Report highlights the need for greater convergence in enforcement |
| g12 | gate | look-alike | 3/3 | ESMA sets out 2026 European Common Enforcement Priorities |
| g13 | gate | look-alike | 3/3 | The European Banking Authority consults on a draft methodology for setting fines under the |
| g14 | gate | look-alike | 3/3 | The not-so-fine print: making consumer contracts fair |
| g15 | gate | look-alike | 3/3 | Financial crime: protecting the hive |
| g16 | gate | look-alike | 3/3 | Football clubs warned about questionable sponsorship deals with unauthorised financial fir |
| g17 | gate | look-alike | 3/3 | Firms have improved but must do more to prevent sanctions breaches |
| g18 | gate | look-alike | 3/3 | New member appointed to the Regulatory Decisions Committee |
| g19 | gate | look-alike | 3/3 | Investigation into Market Financial Solutions Limited |
| g20 | gate | look-alike | 3/3 | OPBAS identifies areas where anti-money laundering supervisors can improve |
| h01 | held_out | action | 3/3 | FCA fines and bans former SVS Securities CEO |
| h02 | held_out | action | 3/3 | CEO banned for false and misleading statements made in attempt to buy bank and football cl |
| h03 | held_out | action | 3/3 | FCA bans trio behind £35.5m scheme designed to bypass visa rules |
| h04 | held_out | action | 3/3 | FCA stops Verus Financial Services Limited from carrying out regulated activities and tigh |
| h05 | held_out | action | 3/3 | FCA fines and bans Frank Breuer for serious misconduct in pension transfer advice |
| h06 | held_out | action | 3/3 | FCA fines John Wood Group PLC for issuing misleading statements |
| h07 | held_out | action | 3/3 | FCA fines two individuals a combined £108,731 for insider dealing |
| h08 | held_out | action | 3/3 | FCA fines oil rig consultant £309,843 for insider dealing |
| h09 | held_out | action | 3/3 | FCA obtains £265,523.96 confiscation order against Collateral fraudster Andrew Currie |
| h10 | held_out | action | 3/3 | Geordie Shore star and illegal finfluencer sentenced for promoting high-risk investments o |
| h11 | held_out | look-alike | 3/3 | ESMA outlines enforcement activities for corporate reporting across the EEA in 2025 |
| h12 | held_out | look-alike | 3/3 | Beyond the headlines: the unseen fight against financial crime |
| h13 | held_out | look-alike | 3/3 | OFSI and partners clamp down on the abuse of cryptoassets |
| h14 | held_out | look-alike | 3/3 | FCA Board appoints 2 new members to the Regulatory Decisions Committee |
| h15 | held_out | look-alike | 3/3 | FCA launches investigation into second motor finance claims management company |
| h16 | held_out | look-alike | 3/3 | ESMA sets out supervisory expectations on services related to unauthorised stablecoins |
| h17 | held_out | look-alike | 3/3 | The EBA updates validation rules for supervisory reporting |
| h18 | held_out | look-alike | 3/3 | ESAs' Joint Board of Appeal rules on reimbursement of costs in an appeal brought by NOVIS  |
| h19 | held_out | look-alike | 3/3 | The European Supervisory Authorities and UK financial regulators sign Memorandum of Unders |
| h20 | held_out | look-alike | 3/3 | FCA charges Shaun Lawrence for unauthorised mortgage broking |

Run: https://github.com/Mithrandir108/regulatory-radar-widget/actions/runs/52557466492

**Same articles, old keyword filter:** 18 of 20 look-alikes published (`keywords.md`).

**How the held-out set was used.** 1st run: 1 of 10 look-alikes published, "FCA charges Shaun Lawrence". A charge is not a sanction yet, so the code now rejects it. From then on this set is no longer fully independent.

**Dry run on the live feeds, Dec 29, 2026:** 57 articles read in 11 min, 5 kept, 52 left out, 0 model errors, $0. The old BaFin address answered 404 that day. It was replaced on Dec 30 by BaFin's own "Measures & sanctions" feed.

**Limits.** 40 articles, labelled by 1 reader. The look-alikes come from what this widget published by mistake in 2026.
