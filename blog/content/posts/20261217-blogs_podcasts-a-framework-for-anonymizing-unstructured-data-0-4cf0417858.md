---
title: "A Framework for Anonymizing Unstructured Data"
date: 2026-12-17T08:57:56+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "机器学习", "Security & Privacy", "AI Research", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:c6a1098688b24d1907aa55a5e9dc341bc5e82344312fd67fa109df6a8966a31d"
source_payload_sha256: "sha256:4f29f7621a0da67d33510e815fe634cb5bc3c8588e03019698c59918e5a03e6c"
observation_id: obs_4cf04178583b6de7da270599825c39a2a13e55b22f2986e416c765edc5a145ba
event_id: evt_6c26798d52c4f4609c1d33925f08bea7ef6a2df493be0033b379c5b81fc1cf51
revision_id: rev_8d80a5860360a6f9ae5e54d881686caa21e32e44fa16247867378109fd1c4726
source_published_at: 2026-12-17T00:30:37Z
first_seen_at: 2026-12-17T00:56:33.763060Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 45
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://engineering.fb.com/2026/12/16/security/a-framework-for-anonymizing-unstructured-data
parent_observation_id: null
last_seen_at: 2026-12-17T00:56:33.763060Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://engineering.fb.com/2026/12/16/security/a-framework-for-anonymizing-unstructured-data](https://engineering.fb.com/2026/12/16/security/a-framework-for-anonymizing-unstructured-data)
- **发布域名**: engineering.fb.com

## 来源摘要/节选

> Anonymization of unstructured data is a hard problem for the industry to solve.
>
> At Meta, we’ve developed a set of data transformation techniques that reduce identifiability rates of unstructured text so that the possibility of re-identification, whether by an external intruder or through internal attempts to reverse the process, is very low.
>
> This blog post outlines our motivation for building these techniques, how they work, and how we intend to continuously improve them.
>
> Meta’s vision is to build personal superintelligence that works for everyone.
>
> To make this vision a reality, we want our generative AI products to understand and interact effectively with people all over the world. This means teaching our models to speak more languages, with a deep understanding of regional dialects and cultural contexts. We also want our models to be useful to everyone. This means, among other things, giving them the ability to support agents like Muse.
>
> One of the ways that we instill these capabilities in our AI products is through the data we use to train our models. Some of the data that is most effective comes from our apps and services. This includes, for example, some of the posts people make in Facebook Groups, which are rich with global languages and regional conversational syntax, and include the practical, everyday questions people ask and discuss, from fixing a noisy car, to knowing the latest fashion, to finding age-appropriate gifts.
>
> These kinds of data are full of patterns we want our models to learn, but they may also contain personal information that we don’t want our models to be trained on. When people post on our platform, they share details about themselves, their friends, and their families. They have an expectation that this information only reaches its intended audience. And very often there is no practical value to including these personal details in model training: We only want our models to learn useful patterns from these data, not personal details about our users.
>
> We’ve spent the last two-plus years building a range of techniques to find and remove personally identifying information (PII) before training, so that our models are only exposed to the information they need. Today we want to share details about these techniques, and how we decide when to apply them to certain data. In particular, we’re going to focus on a framework we’ve developed for unstructured data anonymization. We will also explore various trade-offs associated with deploying these techniques that must be taken into account on a case-by-case basis.
>
> What Is Unstructured Data Anonymization?
>
> When an organization claims that data are anonymous, it must meet specific privacy standards. Under many data privacy laws, anonymization means transforming data so that a person can no longer be identified by any means reasonably likely to be used, whether from the data alone or in combination with other available information.
>
> Anonymization is already a well-established practice in areas like healthcare and finance. But most of the industry-standard techniques that exist today were built to handle structured data that comes in tables with clearly schematized fields and values, such as spreadsheets with employee payroll information, demographic data from a census, or patients’ health information from a clinic.
>
> Applied to unstructured data, which is the kind of data that exists on our platforms (i.e., free-form text, images, audio, and video), industry anonymization techniques and standards are much less mature.
>
> The attributes that make unstructured data identifying are more varied, harder to detect with standard detection tools at scale, and they can be influenced by non-obvious contextual attributes hidden in the data. This means unstructured data can’t be anonymized with 100% accuracy. It has to be measured to show that an intruder would not reasonably be able to find any PII, even if they gained access to the transformed data.
>
> We’ve built a framework that aims to address these inherent challenges by defining (a) a set of transformations that can be used to reduce the identifiability of unstructured data while retaining the useful patterns, and (b) a measurement framework that determines how robust the data are to re-identification efforts post-transformation. That framework is described below in detail.
>
> What is the Framework and How Does it Work?
>
> The framework is implemented through a six-step process. Its exact application varies somewhat by type of unstructured data, and we expect it to evolve alongside AI. The description and examples below focus on textual data.
>
> The six-step process is:
>
> Remove structured metadata
>
> Detect potential identifiers
>
> Identifiability risk assessment
>
> Remove or replace identifiable information
>
> Measure residual identifiability
>
> Ring-fence the anonymized data
>
> 1. Remove Structured Metadata
>
> Before transforming the unstructured data, we strip all structured information and metadata that could link the content back to someone’s account, such as their Instagram or Facebook account name or ID. What’s left is isolated unstructured content with no link to Meta’s ecosystem. This prevents internal ID mappings or other metadata from being used to link transformed data back to the data owner or other users.
>
> In the example below, the Facebook Group post and the account of the person who posted it are disassociated from the text, along with their structured identifiers in our systems.
>
> 2. Detect Potential Identifiers
>
> We then scan the unstructured content for anything that could possibly help identify an individual. We do this by finding and tagging “identifiers,” which include “direct identifiers” which are identifying on their own (e.g., full names, phone numbers, and email addresses), as well as “indirect identifiers,” which are not identifying alone but can become identifying in combination or context (e.g., partial names, imprecise locations, dates of birth, and ages).
>
> In the example below, our tools have flagged eight direct identifiers (names, phone numbers, and email addresses) and more indirect identifiers including age, employer, and imprecise location.
>
> We do this using a suite of machine learning (ML) and large language model (LLM)-based solutions, some of which we’ve developed in-house. For any given dataset, we configure a set of the best available solutions depending on the type of data.
>
> Most often, we use an in-house tool called Privacy Named Entity Recognition (PriNER) for this task. PriNER is a specialized fine-tuned GLiNER model with an mmBERT backbone (an encoder-only language model trained on over 1,800 languages) that identifies and labels exact spans of potentially identifying text.
>
> The benefit of this approach is that PriNER can use surrounding context to evaluate whether a span maps to one of our identifiers, rather than relying only on fixed patterns (such as phone number formats). PriNER is also less compute-intensive than LLM inference.
>
> Our training and evaluation data combines human-annotated real-world text with synthetic examples to improve coverage of infrequent identifiers, such as passport and Social Security numbers. We’re continuously expanding the languages and identifier types covered, and fine-tuning on complex document types, including longer documents, multi-turn conversations, and text associated with multimodal media like image captions, optical character recognition (OCR) extractions, and audio transcripts. Today, our solution is able to detect 31 granular personal identifier types (shown below) across 63 languages.
>
> Names and contact details: full names; email addresses; phone numbers.
>
> Accounts and authentication: Meta product identifiers; non-Meta usernames and handles; authentication secrets (such as passwords, API keys, and access tokens).
>
> Government identifiers: driver’s license numbers; government-issued IDs; individual tax IDs; passport numbers; resident registration numbers (RRNs); Social Security numbers.
>
> Financial identifiers: bank account numbers; payment card numbers; bank routing numbers; cryptocurrency identifiers; international bank account numbers (IBANs).
>
> Devices and networks: IP addresses; MAC addresses; mobile equipment identities (IMEIs); mobile identification numbers (MINs); unique device identifiers (UDIDs).
>
> Addresses and vehicles: street addresses; GPS locations; license plate numbers; vehicle identification numbers (VINs).
>
> Personal details: partial names; ages; dates of birth.
>
> General locations and vehicle details: imprecise locations (such as a city); general vehicle identifiers (such as make or model).
>
> When we benchmark PriNER against leading identifier detection tools on real user-generated content from Facebook and Instagram, we find that our model performs as well or better than those tools, across most languages and use cases.
>
> While we’ve invested heavily in PriNER, we’ve also built a flexible and dynamic system of tools around identifier detection to ensure we are deploying the optimal tools for every data type. For example, we’ve created a fine-tuned version of OpenAI’s Privacy Filter (OPF) trained on Meta’s unique style of data. We also have a set of in-house regular expression libraries and LLM-based detection models that we can deploy, in combination with PriNER. We continually evaluate these different detection configurations to help ensure that our detection performance stays state-of-the-art.
>
> Step 5 explains how we measure and hold an internal bar designed to ensure high performance.
>
> 3. Identifiability Risk Assessment
>
> Once we’ve detected potential identifiers and flagged any data that could contain PII, the next step is to verify if each detection is correct. There’s a chance of false positives such as public location names that contain a full name (e.g., Aéroport de Paris-Charles de Gaulle). There’s also PII that isn’t identifiable on its own, even with surrounding context. For example, referring to someone only by a common first name (e.g., “John”) doesn’t narrow down the identity of a specific individual to a meaningful degree, just as mentioning a “doctor in New York” doesn’t lead to identifying a particular doctor or any of their patients.
>
> Identifiability risk assessment helps ensure that we only apply remediations to PII that actually identifies a person. We do this by applying a rule of thumb: If the combination of identifiers in a piece of content could be used to narrow someone down to fewer than 100 people an identifier must be removed or replaced. This threshold is chosen to align with k-anonymity techniques in structured data.
>
> The examples below illustrate how our policy would rule under various assessments.
>
> Low risk = group size &gt;100, high risk = group size ≤ 100.
>
> This check is inherently imprecise because measuring exact population sizes for each open-ended combination of PII is infeasible. So we use LLMs to reason about the group size by assessing the content in full. Leveraging LLMs allows us to operationalize this evaluation effectively at scale, however it’s important to continuously test the effectiveness of such checks in offline evaluations.
>
> We also account for inherently public information, i.e., information that is (a) about public figures in a public context (the author is not privy to private information about them), (b) from widely available public media, or (c) about a business (see illustrations below). When this information is already generally available publicly, off of Meta’s platforms, we don’t consider it a privacy loss for the information to be included in the dataset, and we allow it to remain in the data without remediation.
>
> In the example below, we would determine that eight of the 14 detected spans are identifiable, shown in red. The other six, shown in green, are not identifying in this example.
>
> Personal names and contact details automatically require remediation; home location and employment could identify a person in combination, and also need remediation. Once those details are removed or replaced, “Houston” and “34” can remain because the remediation of other identifiers makes these details too generic to identify the original subject of the post.
>
> Court and club information such as “200 Elm Avenue,” “(713) 555-0123,” and their email address is public information.
>
> 4. Remove or Replace Identifiable Information
>
> After the identifiability risk assessment is complete, we remove all the information flagged as “high risk,” usually by replacing it with synthetic data, though we may also delete or redact the information.
>
> We prefer replacement because it keeps data realistic for training. And in the unlikely event some PII passes the identifiability risk assessment, replacement hides it among synthetic data, making it generally indistinguishable to the reader.
>
> We don’t use anyone’s known PII for replacement, so overlap with real people is coincidental. And once the replacement is made, the mapping back to the original span of PII is deleted so that the replacement can’t be reversed.
>
> Replacing information with synthetic data while retaining the patterns of the original is a complex challenge. We need to be careful, for example not to replace a male name with a female name, or not to introduce a factual mistake that would feed misinformation into the model’s training data.
>
> We track how well we are doing by evaluating our replacements across a number of quality axes, including (but not limited to):
>
> Axis
>
> What We Check
>
> Why It Matters
>
> Context Preservation
>
> The replacement fits the setting; a Lagos address stays Lagos-shaped, “my doctor” doesn’t become “my professor.”
>
> If regional names and locations drift toward a generic default, a model will fail to learn a regionally diverse set of patterns, languages, and cultural contexts
>
> Semantic Consistency
>
> References to the same person move together: name, nickname, username, pronouns.
>
> If we replace inconsistently, the text will no longer make sense
>
> Factuality
>
> Dates, ages and places stay coherent; known facts aren’t replaced with wrong ones.
>
> Anonymization should remove who someone is, not corrupt what’s true and publicly known.
>
> Coherence
>
> Grammar and tone stay intact; a phone number is still shaped like one.
>
> Mangled text surfaces later as stilted or malformed output.
>
> 5. Measure Residual Identifiability
>
> The process in steps 1-4 is inherently imperfect. Even the best detection models can’t catch 100% of identifiers, LLMs can make the wrong identifiability risk assessment call on edge cases, and the replacement process can miss something it was supposed to change, or produce obvious replacements that don’t effectively hide real data.
>
> We therefore run an independent test to ensure the “Residual Identifiability Risk” (RIDR) is below a certain threshold. The idea behind RIDR is simple:
>
> Any remaining identifiable information (post-transformation) makes the data less anonymous
>
> The more hidden the remaining identifiable information is among fake information, the safer it is
>
> Our measurement approach ensures that in order to consider a dataset anonymous, the remaining identifiable information must be sufficiently rare, and/or there must be sufficiently high ratio of fake to real identifiers, such that the cost of a “motivated intruder” identifying even one person should be far higher than it is worth.
>
> The Motivated Intruder Model
>
> We measure RIDR by modeling how a motivated intruder would search the data for PII and estimating how often they would succeed.
>
> That requires making assumptions about how an intruder would behave. In our model, we assume that the hypothetical intruder has obtained the entire anonymized dataset. This is unlikely to happen in practice, but we model the scenario to ensure that we hold a very high bar in reducing the data’s identifiability, even under extreme circumstances. We assume the intruder’s goal is to identify as many real people as they can. They know the data has been through the above transformation, so they know some of the personal information they encounter is fabricated. They do not know which pieces are fabricated, which records still describe a real person, or how many such records exist.
>
> Given that, we model their behavior as follows.
>
> They work through the data in no particular order: With no signal to prioritize, we model as though they pick records at random and read each one in full.
>
> They use the best available technology: Given the size of the data we anonymize, we don’t assume that the intruder checks all the data by hand. Instead, we model our risk on the basis that the intruder will use a frontier LLM for their tasks.
>
> Within a record, they judge each candidate: The intruder looks for anything resembling personal information, and for each thing they find they make a call: Is this real, or is it one of the replacements? Both steps are imperfect, and we model the process assuming they will overlook some real information and mistake some of the fake identifiers for real information.
>
> Anything they judge to be real, they try to verify: Deciding whether a name, a place, or a date describe an actual person requires corroboration from outside the dataset, and it costs real time and/or money to successfully verify a real identity. If their verification attempt shows the data to be fake, the attempt fails but the time and cost are spent anyway. If the attempt succeeds, they will have some identifiable information in hand to exploit.
>
> They are not infinitely patient: Given the above cost, we assume the intruder will have some cost-driven patience budget for dealing with verifications. Within a single record, we assume they will tolerate only so many failed attempts before setting it aside and moving to the next record. Across the dataset, we likewise assume they will abandon the attack altogether if they find that most of the records contain only fake information.
>
> Perfect identifier detection: The intruder detects all identifiers (synthetic or real) and never detects anything that is not an identifier. This is a very unrealistic but conservative assumption, it makes the attack much stronger but simplifies the treatment of the problem.
>
> This is one among several models of intruder behavior that we could test, and we plan to continually update which models we test to ensure that the framework is robust to a number of different intruder behaviors.
>
> For example, we’ve chosen to focus on a model in which the intruder attacks the dataset at scale, with reasonable access to widely available external sources. We assume that the intruder is not skilled in investigative or detective work, that they have finite resources for the attack, and that they don’t have a predefined set of targets they are attempting to de-anonymize. We also assume that the primary way the attack is conducted is by searching for identifiable information, and not from other indirect methods such as writing style inference.
>
> We believe that data that is robust to the random, scaled attack model we’ve chosen is very likely robust to several other types of attacks, and we intend to actively test this hypothesis and adjust our attack model if needed.
>
> Residual Risk Measurement
>
> RIDR estimates how often a motivated intruder with the above behavior would be successful in identifying real individuals. It’s the number of identifiable documents an intruder would discover before running out of patience, as a proportion of the full dataset:
>
> Where:
>
> Extractable Prevalence is the share of records where we estimate an intruder would discover identifiable records if they scrutinized each one individually, according to the above behavioral model.
>
> Patience Burn Rate is the share of records where an intruder would be forced to spend costly time and money verifying information they judged to be real, but turns out to be fake.
>
> P is the maximum patience of the intruder, i.e., how much wasted effort they tolerate before abandoning the dataset, expressed as a share of the total dataset. For example, P=20% assumes the intruder would abandon the attack once they’ve wasted verification efforts on 20% of the records.
>
> The min function caps the effect of the patience parameter in cases where there is not enough fake information to exhaust the intruder’s patience. For example, if P=20%, but Patience Burn Rate is only 10%, we would assume the intruder would eventually make their way through the entire dataset and discover all possible identifiable information.
>
> Unpacking the Formula
>
> The RIDR formula becomes more complex as we estimate the values for these key terms.
>
> For example, we can look at Extractable Prevalence as the average probability of extracting a real identity from a given document, or Extractable Prevalence = AVG(Pextract). And we can look at Patience Burn Rate as the average probability that the document burns patience, or Patience Burn Rate = AVG(Pburn)
>
> Pextract and Pburn are not quite as simple as counting rows with identifiable information and ones without, because an intruder may discover multiple potential identities within one document, and each of these may require an independent attempt at verification. Similar to the patience burn rate at the dataset level, we assume the intruder has a patience burn rate at the document level, expressed as k,which is the number of failed verification attempts the intruder will tolerate within a document before moving to the next document.
>
> Pextract  is then the chance that one document gives up a real identity before failing k attempts. Pburn is the chance that all k attempts fail for a given document.
>
> That gives us:
>
> Where:
>
> Pattempt = the probability that a document triggers at least one attempt by the intruder (i.e., at least one instance is recognized as real PII, correctly or incorrectly).
>
> Pyield = the probability that an attempt is successful.
>
> Those two formulas model the attempts as a Bernoulli race: Each attempt is treated as independent of the others, successful with a fixed probability Pyield. The record gives up an identity if a successful attempt arrives before k failures, and burns patience if k failures arrive first. Treating the attempts as independent is an approximation: the intruder really works through a finite set of identifiers, so an attempt spent on verifying a replacement can serve to eliminate the replacement from the overall pool of identifiers that remain, making what remains a potentially richer pool. It is exact at k of 1, where nothing has been depleted yet, and it converges to exact as records hold more identifiers.
>
> We calculate Pattempt and Pyield by observing the actual rate of real identifiable information and the actual rate of fake identifiable information that exists in the dataset post-transformation, and making an assumption about the rate at which an intruder would be able to spot the real versus the fake without costly verification. That gives us:
>
> Where:
>
> nreal =  real identifiable instances we failed to detect or replace.
>
> nsynth  = the identifiable instances we successfully replaced with synthetic identifiers.
>
> Areal = the rate at which an intruder correctly identifies a real identifiable instance as real.
>
> Asynth  = the rate at which an intruder correctly identifies a fake identifiable instance as fake (without costly verification).
>
> Pyield carries an approximation too. How many identifiers of each kind actually draw the intruder’s attention in a given record is random, so the successful share of what they attempt is random too, and the formula uses the expected counts rather than the realized ones. This is a plug-in approximation. It also converges as the counts grow, since they settle onto their averages.
>
> Ultimately, the RIDR formula above can be calculated with these six variables: nreal, nsynth,  Areal,  Asynth , P, and k. The last four of these are assumptions that we make about the intruder’s abilities and behavior. But nreal and nsynth  are real results that must be measured from the data itself.
>
> Judge Assessment
>
> To estimate nreal and nsynth, we sample the transformed data and evaluate its identifiability through an LLM judge, calibrated to a human-annotated “golden dataset,” to determine how much identifiable information remains. Sampling lets us use the highest-compute method available, generally the most powerful frontier LLM, to replicate a highly

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。