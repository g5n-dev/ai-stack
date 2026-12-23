---
title: "Centralize your dashboards in AWS Quick with agentic BI migration"
date: 2026-12-24T04:41:04+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "生成式 AI", "Prompt 工程", "Announcements", "AWS Quick", "Intermediate (200)", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:3936694073d7dcbd8ac27bdf5f462269270d48e9bf4b07ee347de70c041ad889"
source_payload_sha256: "sha256:75b2066b942ba40b6543b9209d92654b5ee46c051443e60d8c68df7d1dd7b316"
observation_id: obs_70d83c168d3642932b57ea71e890f1dc4146a221e6fc2105ed5df525a3a916b2
event_id: evt_c3cadf1e22e9d09e63a96625ad4311212c7ff9371be122ddc0e7487ba842a6fb
revision_id: rev_b9ae22042a0faf6ffd0013f36b38b9c53c9ff945cb2257a6ccf27e71e74790c5
source_published_at: 2026-12-23T16:21:50Z
first_seen_at: 2026-12-23T20:39:54.832951Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 65
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/centralize-your-dashboards-in-aws-quick-with-agentic-bi-migration
parent_observation_id: null
last_seen_at: 2026-12-23T20:39:54.832951Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/centralize-your-dashboards-in-aws-quick-with-agentic-bi-migration](https://aws.amazon.com/blogs/machine-learning/centralize-your-dashboards-in-aws-quick-with-agentic-bi-migration)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> When you centralize your dashboards in AWS Quick, your users don’t see the data pipelines. They see their dashboards. When a move to a new business intelligence (BI) service delays those dashboards, the business feels it right away.
>
> For teams bringing Tableau and Power BI dashboards to AWS Quick, migrating dashboards by hand is much slower than migrating them with programmatic or agentic tools. Today, you recreate each chart, calculated field, and filter one at a time, and the effort grows with every dashboard in the backlog.
>
> BI migration in AWS Quick turns the rebuild of each dashboard into a single conversation. Upload a Tableau or Power BI file, approve a plan, and get a working analysis, plus a report of anything left to finish. Once your dashboards are in Quick, the same users can ask questions in natural language, dig into the why behind a number, and act on it in one place.
>
> AWS Quick is an AI-powered unified intelligence service that connects governed enterprise data and enterprise content, so teams can explore, analyze, and act from one place. With Quick chat, you can ask an AI agent to do work across your data, documents, and applications in natural language.
>
> In this post, we introduce BI migration in AWS Quick, a built-in skill that rebuilds an existing Tableau or Power BI dashboard as an AWS Quick Sight analysis, right from Quick chat. We walk through how to pick the dashboards to move, prepare a dataset, run a migration, review the plan and migration report, publish the result, and we cover key considerations.
>
> What’s new: BI migration in AWS Quick
>
> An analysis is where you build and edit visuals, filters, and calculations in AWS Quick Sight. When it’s ready, you publish it as a dashboard that others can view. The following diagram shows how a migration moves from your source file to a finished analysis.
>
> Figure 1: How BI migration works in AWS Quick
>
> Say your BI team keeps a weekly sales dashboard in Tableau. Today, an analyst opens the workbook on one screen and a blank analysis on the other. They recreate each chart, rewrite each calculated field, and re-add every filter and parameter. Then they compare the two side by side to see what’s off. Then they do it again for the next dashboard. What you want is to hand Quick the workbook and start from a finished draft.
>
> You can now ask Quick to migrate the dashboard in natural language. Quick reads the source, checks your datasets against the fields it uses, and shows you a plan before it builds anything. After you approve it, Quick builds the analysis, checks its work against the plan and corrects items that don’t match. The migration rebuilds sheets, charts, layout, colors and fonts, calculated fields, filters, and parameters. This includes Tableau level of detail (LOD) expressions and table calculations, and Power BI Data Analysis Expressions (DAX) measures. The migration report lists each item as migrated, approximated, or not migrated, with a plain reason.
>
> With this launch, we’re bringing dashboard migration from Tableau and Power BI into Quick chat. It converts one dashboard per migration and builds on Quick datasets you create first. A dataset is the prepared data, from a file or a connected source, that an analysis reads from. BI migration skill reads only the dashboard design from the source file. It doesn’t load data from Tableau extracts or the Power BI data model, and the analysis uses the Quick datasets you choose.
>
> Prerequisites
>
> Before you begin, make sure that you have the following:
>
> AWS Quick access: An AWS Quick account where Quick agentic features are available, with access to Quick chat on the web or in Quick Desktop.
>
> Role: Author Pro or Admin Pro access in AWS Quick Enterprise Edition. For details, see Migrating Tableau and Power BI dashboards with chat.
>
> Source dashboard: A Tableau workbook (.twb or .twbx), a Power BI report (.pbix or .pbit), or a Power BI project (PBIP) as a .zip file. You can also pick a dashboard from a Tableau or Power BI account connected to Quick instead of uploading a file.
>
> Datasets: The data behind the dashboard already loaded into one or more Quick datasets. BI migration builds on existing datasets. For details, see Creating datasets.
>
> Security (optional): If the source dashboard restricts what people can see, set up row-level security or column-level security on the Quick dataset before you share the migrated analysis.
>
> Mode: We recommend using Smart mode for migrations.
>
> Use case
>
> AnyCompany Retail runs its sales reporting in Tableau and wants to bring its analytics together on AWS, where its data already lives. In this walkthrough, you migrate its Sales Revenue workbook: two dashboards built from nine worksheets covering revenue, profit, cost, sales channel, and category. A pilot of 10 to 15 representative dashboards can be a good way to size a full move before committing to it.
>
> How it works
>
> BI migration centers on three steps: preparing the data, migrating the dashboard, and publishing the result. Let’s start with the data.
>
> Prepare the dataset
>
> BI migration builds on data you already have in Quick, so the dataset comes first.
>
> In AWS Quick, create a dataset from the data behind the dashboard. For steps, see Creating datasets. For this example, create a dataset named Sales Revenue from the same data the workbook uses.
>
> Figure 2: The Sales Revenue dataset in AWS Quick
>
> Migrate the dashboard
>
> With the dataset ready, ask Quick to migrate the dashboard and let the agent do the rebuild.
>
> In AWS Quick, open chat and upload the Tableau workbook, SalesRevenue.twbx. If your Tableau or Power BI account is connected to Quick, you can ask Quick to migrate a dashboard from it instead and pick the dashboard from a list.
>
> Enter your request in the prompt box. The following is an example: “Can you migrate this Tableau dashboard? I’ve attached the Tableau workbook file.”
>
> Quick reads the workbook’s dashboards, visuals, and calculations. It names the new analysis after the source by default, and you can ask for a different name. Optionally, attach a screenshot of the original dashboard, so Quick has a visual reference.
>
> Figure 3: Uploading the Tableau workbook in Quick chat
>
> Select the Quick dataset (or datasets) the dashboard should use. Quick checks each one against the fields the dashboard uses. If a field is missing or has the wrong type, it tells you what to fix before anything is built. Quick also runs a test query to check that each dataset’s data loads. Fix the dataset and Quick checks again or choose to continue.
>
> Figure 4: Dataset check results
>
> Quick opens the migration plan next to the chat. It lists the sheets, visuals, calculated fields, filters, and parameters that will be created, how anything without a direct match will be approximated, and why an item won’t be included.
>
> Figure 5: The migration plan, ready for review
>
> To change the plan, describe what you want in chat, or choose a row in the plan to point Quick at a specific item. The following is an example: “Show profit by country as a filled map instead of points.”
>
> When the plan looks right, choose Execute migration. This creates the analysis in Quick. Nothing is published.
>
> Before handing the analysis back, Quick checks it against the plan you approved and corrects items that don’t match. Open the new Quick Sight analysis from the link in chat and compare it with the original dashboard. Migration time depends on the size and complexity of the dashboard.
>
> Figure 6: The migrated Sales Revenue analysis in Quick Sight
>
> Read the migration report. It groups each item into Migrated, Approximated (with what differs), and not migrated (with why), plus warnings. If Quick created a custom theme to carry the source colors and fonts, the report names it. This is your to-do list for finishing the analysis.
>
> Figure 7: The migration report
>
> Finish the analysis (optional). Keep refining in chat or in the analysis editor. For more information, see Editing an analysis with chat. For example, add the company logo back by hand, because images aren’t migrated.
>
> Publish and share
>
> When you’re satisfied with the analysis, choose Publish to create a dashboard and share it with Quick users or groups. If the original dashboard restricted data by user or region, confirm that row-level security (RLS) is configured on the dataset first. Sharing, permissions, and schedules aren’t carried over from Tableau or Power BI, so set them up in Quick after migration.
>
> Figure 8: Sharing the published dashboard
>
> Repeat the same flow for the rest of your pilot set, using each migration report to track which dashboards are finished and which need a few manual touches.
>
> To move a larger set, work in batches by priority. Group dashboards that share a dataset so you prepare the data once, then migrate them one after another and use each migration report to track what’s finished.
>
> Beyond the dashboard
>
> Once the dashboard is live in Quick, your users open it the same way they always did. But now they can do more than read it.
>
> For example, a regional manager notices revenue dipped and asks Quick chat: “Why did revenue drop in North America in November?” Quick looks across the same governed data behind the dashboard and points to the categories and channels behind the change. From there, she can ask follow-up questions or share what she found with her team, without waiting on the BI team for a new report.
>
> Figure 9: Asking Quick chat about the migrated dashboard
>
> For your BI team, that means fewer one-off report requests, and more time for work that moves the business forward.
>
> With the migration workflow covered, let’s look at the considerations you should be aware of.
>
> Things to know
>
> Here are some important considerations to keep in mind when using BI migration. For the full list, see Migrating Tableau and Power BI dashboards with chat.
>
> BI migration is available in Quick chat on the web and in the AWS Quick desktop app, wherever Quick agentic features are available.
>
> You approve before anything is built. Asking a question or requesting a change doesn’t start the build. The build starts when you choose Execute migration or give an explicit yes.
>
> Row-level security isn’t migrated. Set up RLS on the Quick dataset before you share the migrated analysis.
>
> The migration runs in your own Quick account on datasets you can already access. It reads only the dashboard design from the source file and doesn’t load data from Tableau extracts or the Power BI data model. Text in the source file, such as titles, captions, and formulas, is treated as content to migrate, not as instructions.
>
> You can avoid separate charges. A migration uses Quick agent hours like other chats. Dataset and SPICE usage is billed at standard AWS Quick pricing.
>
> Get started
>
> Here’s how to start migrating your dashboards today.
>
> Try it now: Create a Quick dataset for one of your Tableau or Power BI dashboards, open Quick chat, upload the file, and ask Quick to migrate it.
>
> Run a pilot: Use your Tableau or Power BI usage data to pick 10 to 15 of your most-viewed dashboards, then migrate them to size the effort and spot gaps before committing to a full move. Dashboards nobody has opened in months may not need to move at all.
>
> Read the docs: See Migrating Tableau and Power BI dashboards with chat in the AWS Quick User Guide.
>
> Clean up
>
> If you migrated a dashboard only to try BI migration, delete the test analysis. Also delete any custom theme the migration report names that you no longer use, and any test datasets, so they don’t use SPICE capacity.
>
> Conclusion
>
> In this post, we showed how to centralize your Tableau and Power BI dashboards in AWS Quick with BI migration.
>
> Moving to a new BI service shouldn’t put your team and users on hold. With BI migration, the dashboards your teams rely on every week become AWS Quick Sight analyses without manual rebuilding. You approve the plan before anything is built, and each migration ends with a report of what’s left to finish.
>
> Getting your dashboards into Quick is only the first step. From there, your users can ask questions in natural language, dig into what’s driving a number, and act on it, all in one place.
>
> Start with one dashboard. Upload it in Quick chat and ask Quick to migrate it. To learn more, see Migrating Tableau and Power BI dashboards with chat. Try it with one of your dashboards and let us know what you think in the comments.
>
> About the authors
>
> Kevin Page
>
> Kevin is a Senior Worldwide Generative AI Solutions Architect for AWS Quick at AWS, where he helps customers design and build BI and generative AI solutions. He has more than 12 years at Amazon, including 8 years in enterprise BI as a Senior BI Engineer across Stores, Ads, and the AWS Quick product team.
>
> Gaurav Sood
>
> Gaurav is a Senior Software Engineer on the AWS Quick team, where he builds agentic AI systems that solve complex customer problems reliably and at scale. His background is in building large-scale distributed systems at Amazon.
>
> Zhaolin Liu
>
> Zhaolin is an Engineering Manager on the AWS Quick team, leading the agentic BI migration initiative that moves customers’ Tableau and Power BI dashboards into AWS Quick. Zhaolin has spent seven years building AWS Quick Sight, with deep experience in business intelligence and large-scale distributed systems. Zhaolin is passionate about using generative AI to take the manual work out of analytics, building customer-focused solutions and helping teams deliver reliable, scalable BI products.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。