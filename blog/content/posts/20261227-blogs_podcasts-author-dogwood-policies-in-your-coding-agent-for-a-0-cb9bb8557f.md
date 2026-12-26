---
title: "Author Dogwood policies in your coding agent for Amazon Bedrock AgentCore"
date: 2026-12-27T04:53:27+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "Prompt 工程", "Amazon Bedrock AgentCore", "Foundational (100)", "Technical How-to", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:74d77063aadf39d52885d8b2196f8bd1f979ba5136b2edafebae7fc0b98961a8"
source_payload_sha256: "sha256:8841c06a5ed9155492567873b8d9e9d23032950e1393d72c1b0999d036b79b38"
observation_id: obs_cb9bb8557ff3099be40b7033e4652c7fe4245059beac9724ec83ecdade024496
event_id: evt_9fbed3361e79bc9f203a5179f7627bac398c9f4ebef58498c9f1a549c16baf11
revision_id: rev_add20e21b066e74a76a69648c4a1d5147adbe8e1dee536b914dc6367d0852e9d
source_published_at: 2026-12-22T21:40:14Z
first_seen_at: 2026-12-26T20:52:07.195631Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 73
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/author-dogwood-policies-in-your-coding-agent-for-amazon-bedrock-agentcore
parent_observation_id: null
last_seen_at: 2026-12-26T20:52:07.195631Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/author-dogwood-policies-in-your-coding-agent-for-amazon-bedrock-agentcore](https://aws.amazon.com/blogs/machine-learning/author-dogwood-policies-in-your-coding-agent-for-amazon-bedrock-agentcore)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> Developers often write policy rules while they build an agent on Amazon Bedrock AgentCore, an agentic platform for building, deploying, and operating highly effective agents securely at scale. To enforce those rules, you first turn them into policies for AgentCore policy, a capability of Amazon Bedrock AgentCore that evaluates them against the tool calls that an agent makes through the AgentCore gateway. These policies are expressed in Dogwood, an open-source governance language, which goes beyond checking a single call: it can also express controls across time, such as rate limits, prerequisites, and cumulative caps.
>
> Policy Authoring, a managed feature of AgentCore policy, converts a natural language policy document into Dogwood policies, as we described in our earlier post. The writing-agentcore-policy skill brings the same translation into the coding agent session where you build the agent.
>
> You give the skill a policy document or a single rule, and you point it at your AgentCore gateway or your tool schema files. The skill reads the tools, splits the rules into atomic rules, and identifies which ones map to the tool schema and the policy language. It writes a policy for each rule that maps, and it runs every local check it can before it reports back. The skill sets aside each remaining rule and gives you the reason. When the rules do not provide a detail that a policy needs, the skill reports the choice it made instead of making it silently.
>
> This post builds on the Dogwood, AgentCore policy, and policy authoring concepts from our earlier post. You learn how the skill processes a rule, what it generates, what it leaves to you, and how the wording of a rule shapes the policy you get.
>
> Why author policies in a coding agent
>
> Both Policy Authoring in AgentCore and the writing-agentcore-policy skill translate natural language rules into Dogwood policies. Policy Authoring provides a managed path for creating or updating policies in AgentCore. The skill offers a project-local path for drafting policies alongside the tool code, versioning them with the project, and revising them interactively during development. You can use the skill with a completed policy document, a draft, or a single rule that you describe in the session. The skill changes where authoring happens and where the output lands:
>
> Work in the same project context. The coding agent reads the rules and the agent code from the workspace, and the tools from the AgentCore gateway or from the tool schema files in the project.
>
> Keep policies alongside the code they govern. The skill writes a file into your project. You can version the policies with the tools they reference, even before the AgentCore gateway or its policy engine exists.
>
> Use your existing coding agent environment. The skill works in any coding agent that supports the standard SKILL.md format, and it runs on the model that your agent already uses.
>
> Resolve missing details as you write the policy. The coding agent prompts you when a rule needs a fact that the document does not give, and it records any assumption it makes for your review.
>
> Example: Retail-banking tools
>
> To see how the skill processes rules and which choices it surfaces for your review, we use the retail-bank customer-servicing agent from our earlier post. The agent verifies callers, files disputes, retrieves case notes, and issues refunds. Its tools belong to the BankingTools target of an AgentCore gateway that uses an OAuth (CUSTOM_JWT) authorizer:
>
> Tool
>
> Purpose
>
> Inputs
>
> Outputs
>
> verify_identity
>
> Perform step-up verification of the caller
>
> account
>
> verified
>
> file_dispute
>
> Open a dispute about a charge
>
> account, charge_id, description
>
> case_id, acknowledgment
>
> get_dispute
>
> Retrieve a dispute and its analyst notes
>
> case_id
>
> case_id, description, analyst_notes, status
>
> issue_refund
>
> Issue a refund against a disputed charge
>
> account, charge_id, amount
>
> refunded, receipt_text
>
> The descriptions, notes, acknowledgments, and receipts are free-text strings. Account, charge, and case identifiers are strings. The fields verified and refunded are Boolean values, and amount is an integer number of cents.
>
> The skill reads these tools from the AgentCore gateway or from tool schema files, including Model Context Protocol (MCP) tool schemas, OpenAPI 3, or Smithy JSON AST. It then generates the action schema, which lists the tools and fields that a policy may name, so every policy refers only to what the schema declares. The action for a tool is named after its target, for example, BankingTools___issue_refund. Every policy also names the AgentCore gateway in its resource, as AgentCore requires.
>
> Translating a policy document
>
> We put six rules from the bank’s compliance team in a policy document, bank-policies.md, and ask the skill in Kiro CLI to translate it. The request names the tool schema file, the AgentCore gateway ARN, and the authorizer type, and it asks the coding agent not to submit anything. The policy document holds these rules:
>
> The agent may attempt to file at most two disputes against the same account within one hour.
>
> A refund may be issued only if a dispute was successfully filed for the same charge within the past 24 hours.
>
> Reject any dispute filing whose description contains a credit or debit card number.
>
> Block any refund of more than $500.
>
> Refunds are not allowed on weekends.
>
> Reject any dispute filing whose comment contains a U.S. Social Security number.
>
> The following figure shows what the skill reports.
>
> Figure 1: In Kiro CLI, the writing-agentcore-policy skill translates the bank’s policy document. Four policies pass the local checks, and nothing is submitted.
>
> The skill stores each rule as a draft together with its rule text, validates all drafts in one call, and exports the result to the project:
>
> policy_out/bank-policies/
>
> ├── drafts.json
>
> └── translation_result.json
>
> drafts.json holds the drafts as the coding agent wrote them, before validation. translation_result.json is the result to review and version. The result file has two collections: dogwood_translatable holds each policy with the rule it came from and its validation status, and non_translatable holds each rule that was set aside, with its reason. These six rules are already atomic. By contrast, a compound rule would first be split into independently enforceable rules. The following examples show the policy that the skill wrote for each rule, formatted for reading with &lt;gateway-arn&gt; in place of the AgentCore gateway’s ARN. After each policy, we explain what in the rule determined its form.
>
> A rate limit
>
> The agent may attempt to file at most two disputes against the same account within one hour.
>
> forbid (
>
> principal,
>
> action == AgentCore::Action::"BankingTools___file_dispute",
>
> resource == AgentCore::Gateway::"&lt;gateway-arn&gt;"
>
> )
>
> when temporal {
>
> exists (n: Long). (
>
> (count for (t: Timepoint). where (
>
> formerly within 1h (
>
> AgentCore::Action::"BankingTools___file_dispute"::request{
>
> eventResource: resource,
>
> input.account: context.input.account
>
> } &amp;&amp; tp(t)
>
> )
>
> )) == n &amp;&amp; n &gt; 2
>
> )
>
> };
>
> The rule says “attempt”, so the policy counts every ::request event, including filings that a policy denied or that failed. The count includes the call being decided, so the third filing within the hour is the one that is denied. “Against the same account” becomes input.account: context.input.account, which ties the counted filings to the account in the current call. eventResource: resource limits the history to this AgentCore gateway, and AgentCore requires it on every event. The count covers the filings in the current session, because a temporal policy reads the history of the session that the call belongs to.
>
> A required prior step
>
> A refund may be issued only if a dispute was successfully filed for the same charge within the past 24 hours.
>
> forbid (
>
> principal,
>
> action == AgentCore::Action::"BankingTools___issue_refund",
>
> resource == AgentCore::Gateway::"&lt;gateway-arn&gt;"
>
> )
>
> unless temporal {
>
> formerly within 24h AgentCore::Action::"BankingTools___file_dispute"::response{
>
> eventResource: resource,
>
> input.charge_id: context.input.charge_id
>
> }
>
> };
>
> “Only if” makes the rule a requirement on issue_refund, so the skill writes a forbid instead of a permit. A forbid takes precedence over any permit, which keeps the requirement in force even when another policy allows the refund. “Successfully filed” asks for the outcome, so the policy looks for the completed file_dispute call (::response) for the same charge. A filing that was denied or failed does not count.
>
> A check on free-form text
>
> Reject any dispute filing whose description contains a credit or debit card number.
>
> forbid (
>
> principal,
>
> action == AgentCore::Action::"BankingTools___file_dispute",
>
> resource == AgentCore::Gateway::"&lt;gateway-arn&gt;"
>
> )
>
> when {
>
> BedrockGuardrails::SensitiveInformation(["CREDIT_DEBIT_CARD_NUMBER"], [context.input.description]).maxConfidenceScore()
>
> .greaterThanOrEqual(decimal("0.2"))
>
> };
>
> The rule is about the content of free-form text, so the policy calls the Amazon Bedrock Guardrails sensitive-information check on the field that the rule names, description. The rule states no threshold, so the skill uses the default for this check and lists that choice as an assumption.
>
> A threshold in the tool’s units
>
> Block any refund of more than $500.
>
> forbid (
>
> principal,
>
> action == AgentCore::Action::"BankingTools___issue_refund",
>
> resource == AgentCore::Gateway::"&lt;gateway-arn&gt;"
>
> )
>
> when { context.input.amount &gt; 50000 };
>
> The tool description says that amount is in cents, so the skill writes $500 as 50000 and lists that conversion as an assumption. “More than” gives a strict &gt;, so a refund of exactly $500 is not blocked.
>
> Rules the skill sets aside, and what it asks you to review
>
> Two rules are set aside instead of translated. The skill writes no policy for them and reports why, rather than writing a policy that validates but enforces something else:
>
> “Refunds are not allowed on weekends.” A policy can compare the call time to a calendar day and a time of day, but this rule names a recurring day of the week, so the skill sets the rule aside.
>
> “Reject any dispute filing whose comment contains a U.S. Social Security number.” file_dispute has no field named comment. The skill uses a field only when the rule names it the way the schema does. It allows a change of case (such as snake_case to camelCase) or a clear abbreviation, but never a related word. A sensitive-information check on a guessed field would validate but screen the wrong text. If the rule means the dispute description, name description in the rule.
>
> The skill sets both rules aside and explains why in its report, as the following figure shows.
>
> Figure 2: The report lists the two rules that were set aside with their reasons, the assumptions behind the policies, and what was not checked locally but remains for the service to confirm.
>
> The result keeps these rules in the non_translatable collection, so you can rewrite them, move them to a different control, or keep them as a human process. The earlier post describes the common reasons in Knowing what can’t be enforced.
>
> Figure 2 also shows the two other parts of the report. Under the assumptions section, the skill lists each detail that the rules did not give, such as the cents conversion, the default detection threshold, and per-session history counting. It also notes that a “successfully filed” check matches only while the AgentCore gateway is in ENFORCE mode, because AgentCore records ::response events only then. Under the not-checked-locally section, it lists what remains for the service to confirm: the service’s own analysis, and whether a permit exists for the tools that these forbid policies restrict. Without such a permit, the service reports the policies as “Overly Restrictive” when you create them.
>
> How the skill works
>
> The following figure shows how the coding agent and the skill’s validator divide the work of translating a policy document.
>
> Figure 3: How the skill translates a policy document. The coding agent prepares the context and decomposes, routes, and translates the rules. The skill’s validator checks all drafts in one call. The agent repairs failing drafts for up to three rounds and then reports the result.
>
> The agent writes each policy from the schema of the actions that the rule names. When a rule leaves a choice open, the agent follows fixed conventions, so the same wording tends to produce the same policy, and it reports each choice:
>
> Split and route. For a policy document, the skill splits the rules into rules that can each be enforced on their own. It translates each rule that maps to the tool schema and the policy language, and it sets aside each remaining rule with a reason.
>
> Stay in the schema. The skill is designed to use only names that the schema declares. When a rule names an action or field that the schema does not declare, the skill sets the rule aside with that reason instead of substituting a synonym or a related field.
>
> Follow the wording. The words of a rule select the form of the policy, for example, “only if” produces a different effect from “allow … when”, and “attempt” matches a different event kind from “successfully”.
>
> Prompt for missing information. When a rule needs a fact that the document does not give, such as the name of an identity claim, the skill prompts you for it or marks the policy for review.
>
> One validation call checks all drafts in separate stages. The local stages check syntax and schema. The Dogwood command-line tools that ship with the open-source language, when installed, validate the statements that use temporal conditions or guardrail checks. Further local stages check the service’s limits and the AgentCore-specific requirements, such as access to identity claims and the AgentCore gateway resource. If drafts fail, the agent reads all errors, repairs the failing drafts together, and validates again, for up to three rounds by default. You can ask for more. A repair must not drop or weaken a condition or widen a scope. A policy that still fails is kept and marked as invalid. A check that could not run (for example, a Dogwood check when the optional Dogwood command-line tools are not installed) is reported as not checked, never as passed.
>
> One policy at a time
>
> When you provide a policy document, the skill processes its list of rules. You can also give the skill a single rule, for example, “Only supervisors may issue refunds of more than $500.” The coding agent drafts and validates one policy and asks only the questions that affect the policy. In this case, it asks how the AgentCore gateway identifies a supervisor. When you ask to submit, it shows the exact request, writes the policy only after you approve, and reports the service’s findings. If the service rejects the policy, the agent revises it and asks again. The following figure shows this exchange in an interactive session.
>
> Figure 4: In an interactive session, the coding agent asks which token claim marks a supervisor, then writes and checks one policy. Nothing is submitted.
>
> Best practices
>
> The best practices from our earlier post apply unchanged: say whether you mean the attempt or the outcome, state the window, name what the rule is keyed to, and give the threshold and its boundary. For the skill, also keep the following in mind:
>
> Name each field the way the schema names it. A content check must name the field that it screens, and the skill uses only a field with that name.
>
> Give exact identities. On an AgentCore gateway with an OAuth authorizer, give the exact claim names. On an AgentCore gateway with an IAM authorizer, give the exact ARN of each role or user. A label such as “supervisors” causes the skill to ask you for the exact claim or ARN, or produces a policy that is marked for review.
>
> Read the report next to the policies. Validation confirms that a policy is well-formed and fits the schema. It does not confirm that the policy says what you meant. The report lists every assumption and every decision left to you, so review it before you submit.
>
> Check for a permit before you submit forbid policies. Let the skill load the engine’s existing policies. A forbid only restricts, so if no permit exists for the same tool, the service reports the policy as “Overly Restrictive”.
>
> Conclusion
>
> The skill brings AgentCore policy authoring into the coding agent session where you build the agent, and it grounds each policy in the AgentCore gateway’s own tools. It gives you the reason for each rule that it sets aside, reports the fixed conventions that it used for the choices that the rules leave open, and leaves identity facts to you. Before the skill reports the result, it runs every local check it can and then tells you what it could not check. It is designed to ask for your approval before it submits anything.
>
> To get started, add the skill to your coding agent through the Agent Toolkit for AWS, or copy it into your coding agent’s skill directory. On first use, the skill checks its prerequisites and tells you how to install anything that is missing. See the AgentCore policy documentation to create a policy engine and attach it to your AgentCore gateway, and the Dogwood language guide to read or extend the policies yourself.
>
> We also want to acknowledge Min Bai, Chao Shang, Sadat Shahriar, and Wanyu Du, the other Applied Scientists on our team, for their contributions to this launch.
>
> About the authors
>
> Rui Dong
>
> Rui is a Senior Applied Scientist at AWS Agentic AI. During her five years at AWS, Rui has been a key contributor to several AWS products, including Amazon Kendra, Amazon Q Business, and AgentCore policy.
>
> Sandesh Swamy
>
> Sandesh is a Senior Applied Scientist at AWS. During his nine-year tenure at Amazon, Sandesh has made key contributions to Alexa, Amazon Q Developer in chat applications (formerly AWS Chatbot), Amazon Q, and Amazon Bedrock Guardrails. He has extensive experience building models and safeguarding applications built on top of large language models. He’s currently focused on agentic safety with both stochastic and deterministic methods.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。