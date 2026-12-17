---
title: "Build and refine dashboards through conversation in AWS Quick"
date: 2026-12-18T07:39:17+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "生成式 AI", "Prompt 工程", "Announcements", "AWS Quick", "Intermediate (200)", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:e65d06f0713b2e081b4c1f8077f0afe1501695a22d5f45cd049f5b8ca3a37610"
source_payload_sha256: "sha256:c5ceb750fd1e176580d6683d62f3a8b22814a238a3ff50119bd404d1c0265400"
observation_id: obs_2065b295ecbd951f65050d02fb2c99b34952ea0d189f98935f3c3f28c60d941e
event_id: evt_b1b9262fec8cdd088ba23d21f3f8d6e0823a19a8277907f6edbe94969b34ca8c
revision_id: rev_79a6a641e64187d2c8c8c697ac9bb5e8d9e9c78bb4e045bf6c2d80fd78511219
source_published_at: 2026-12-17T21:02:54Z
first_seen_at: 2026-12-17T23:38:01.452601Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 61
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/build-and-refine-dashboards-through-conversation-in-aws-quick
parent_observation_id: null
last_seen_at: 2026-12-17T23:38:01.452601Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/build-and-refine-dashboards-through-conversation-in-aws-quick](https://aws.amazon.com/blogs/machine-learning/build-and-refine-dashboards-through-conversation-in-aws-quick)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> With AWS Quick, you can build and refine dashboards through conversation. Picture a category manager who shares the first version of a weekly review, and the follow-ups start before the meeting ends. Can we see the categories separately? Can margin sit next to revenue? Why is this row blank? Can leadership get one page? Each question is a small analytics job, and each used to send the manager back into the analysis editor to work out which visuals, filters, and calculations to change.
>
> The people closest to the numbers feel this most. Business specialists know what margin should mean, but not the editing steps that produce it, so every follow-up becomes a request to a business intelligence (BI) author. BI authors then spend their time reworking dashboards instead of building the next one. The job is to answer the follow-up while the question is fresh, and to keep the answer trustworthy.
>
> In May 2026, AWS Quick added the ability to generate a multi-sheet analysis from a natural language prompt. That gives you the first draft. AWS Quick Sight, the BI feature of AWS Quick, now carries the rest of the job in the same conversation. You create the analysis and change its visuals, filters, parameters, and calculated fields. You can also add sheets, all in AWS Quick chat or in chat beside the analysis editor. Along the way, Quick asks which chart you meant before it changes anything and shows the expression it wrote. It also tells you when a change hides something you might want to see.
>
> In this post, we show how to take one category review from the first prompt to a finished multi-sheet analysis, and which checks stay with you as the author.
>
> Solution overview
>
> The experience starts in AWS Quick chat and continues in chat beside the analysis editor. AWS Quick chat is where you start: you describe the review you want, check a proposed plan, and generate the analysis. Chat beside the analysis editor is where you refine. The panel docks next to the open analysis and knows which sheet and visuals you have selected, so you can say “make this horizontal” instead of naming the visual. If your words and your selection disagree, your words win.
>
> Figure 1 shows the path this post follows.
>
> Figure 1: The author creates an analysis in AWS Quick chat and refines it in chat beside the analysis editor
>
> The walkthrough uses a synthetic retail dataset named retail_category_sales, with one row per sales line from January 2025 to October 2026. Its columns are order_date, region, channel, category, subcategory, net_sales, cogs, and units_sold.
>
> Prerequisites
>
> You need an AWS account and an AWS Quick Enterprise Edition subscription with at least one Author Pro user, the same requirements as analysis generation. Author Pro users can create content using natural language. Creating and editing analyses in chat is available in these Regions: US West (Oregon), Asia Pacific (Mumbai), Asia Pacific (Singapore), Asia Pacific (Sydney), Asia Pacific (Tokyo), Europe (Frankfurt), Europe (Ireland), Europe (London), Europe (Paris), and South America (São Paulo). For the latest availability, see AWS Regions and related information in the AWS Quick User Guide. You also need a sample dataset uploaded to AWS Quick Sight as a dataset named retail_category_sales with the columns listed earlier. Hint: you can tell AWS Quick to create a synthetic data CSV file for you.
>
> Two built-in skills, Analysis builder and Analysis editor, do the work. They’re listed under Customize &gt; Skills and are on by default. Leave them on: if either is turned off, Quick does not create or edit analyses from chat.
>
> Create the analysis from a prompt
>
> You start in chat. When you name the dataset in your request, Quick finds it and moves on to the plan. If you don’t name one, Quick shows a Select datasets or topics card where you choose one topic or up to three datasets.
>
> Open AWS Quick chat and enter the following prompt. It names the sheets and the measure definition, because a request that names only a chart type gives the plan little to work from.
>
> Create a category-review analysis from retail_category_sales. Put monthly net sales and units sold on a Sales overview sheet. Put category performance, a breakdown by channel, and a table by category and subcategory on a Category detail sheet. Also add an analysis calculated field named Gross Margin Pct: total net sales minus total cost of goods sold, divided by total net sales, summing the amounts before dividing. Do not add it to the generated visuals yet.
>
> If Quick asks which data to use, select retail_category_sales in the Select datasets or topics card, as Figure 2 shows.
>
> Figure 2: The Select datasets or topics card lists the matching dataset
>
> Review the plan that opens in the Session tabs panel, as Figure 3 shows. Quick profiles the dataset and shows a plan before it builds anything. The plan lists the filter controls, the sheets, and the visuals on each sheet.
>
> Figure 3: The analysis plan, shown before anything is built
>
> Choose Revise plan and describe one change. In this example, the plan proposed a pie chart for net sales by channel, so we typed the following prompt.
>
> Show net sales by channel as a bar chart instead of a pie chart.
>
> Quick updated the plan, as Figure 4 shows, and left everything else as it was.
>
> Figure 4: The revised plan shows net sales by channel as a bar chart
>
> Choose Generate analysis, then open the analysis from the link in the chat reply.Figure 5 shows the generated Category detail sheet. To learn more about generating an analysis, see Generate dashboards from natural language prompts in AWS Quick.
>
> Figure 5: The generated Category detail sheet, before any edits
>
> For the category manager, that means walking into the review with the sheets the stakeholders expect already built, instead of starting from a blank canvas.
>
> Quick also reported the expression it wrote for Gross Margin Pct:
>
> ifelse(sum({net_sales}) = 0, null, (sum({net_sales}) - sum({cogs})) / sum({net_sales}))
>
> The field exists in the analysis, and no generated visual uses it yet. That is intentional. A calculated field you request is added to the analysis, but putting it on a visual is a separate decision, and a later section makes it. The expression also contains a choice you didn’t ask for: when total net sales is zero, the result is blank. We come back to that choice.
>
> Refine the analysis with natural language
>
> To change the analysis, open chat beside the analysis editor and select the visual you want to change. Type the following prompt to change a visual, a filter, and a parameter.
>
> Make this bar chart horizontal, with the highest net sales at the top.
>
> In our run, the selected visual was a KPI on Sales overview, not a bar chart. Quick changed nothing and asked which chart we meant, as Figure 6 shows. We chose the category chart, and Quick applied the change to the open analysis, as Figure 7 shows.
>
> Figure 6: Quick asks which bar chart to change, because the selected visual isn’t a bar chart
>
> Figure 7: The category chart is horizontal, with the highest net sales at the top
>
> That answers the merchandising lead’s first question. Anyone opening Category detail sees which category leads at a glance, with the names readable.
>
> Next, add a filter control. The generated analysis already has controls for order date, region, channel, and category on both sheets, so we added one for subcategory.
>
> Add a Subcategory filter control to the Category detail sheet.
>
> Quick added the control to Category detail only. Sales overview still has four controls, so choosing subcategories there doesn’t change the other sheet. Figure 8 shows the controls on Category detail.
>
> Figure 8: The Subcategory control sits with the other controls on Category detail
>
> A stakeholder who wants to look at one subcategory no longer needs a separate report. They pick it in the control, and Category detail follows.
>
> Parameters work the same way. We asked for one.
>
> Add a decimal parameter named MarginTarget with a default value of 0.35.
>
> Quick added it and explained that a parameter does nothing on its own until a control, calculation, filter, or title uses it. It then offered to add a control or a margin-versus-target calculated field. We left it as is. Figure 9 shows the parameter in the Parameters panel.
>
> Figure 9: The MarginTarget parameter in the Parameters panel
>
> Define and revise calculated fields
>
> The Gross Margin Pct field isn’t on any visual. To put it in the table, type the following prompt. The generated table had subcategories across the columns, so we also asked Quick to move them to the rows.
>
> Add Gross Margin Pct to this table, display it as a percentage, and put subcategory on the rows under category.
>
> The column shows one decimal place and carries the label “Gross Margin %”. Margin now sits next to revenue in the same table, defined once, so the merchandising lead and the finance partner read the same number.
>
> Aggregation is part of the business definition here. The prompt asked for total net sales minus total cost of goods sold, divided by total net sales, with the amounts summed before dividing. Averaging the margin of each sales line would weight small orders as heavily as large ones. In the sample data, the average of line margins gives 36.5 percent for Snacks, against 37.4 percent for the ratio of sums. A fluent prompt doesn’t replace checking the expression.
>
> The sample data also has a case that tests the definition. The Sample Packs subcategory, which holds promotional units shipped at no charge, has zero net sales and positive cost. Figure 10 shows that the table leaves its margin blank, which is the choice Quick made when it wrote the expression.
>
> Figure 10: The Sample Packs row has zero net sales, so its margin is blank
>
> A blank row is the first thing a finance partner will ask about. Because Quick showed the expression and its choice, you can answer before the question comes.
>
> Whether a zero-sales row should show blank, zero, or a flag depends on your reporting policy, and the author owns that choice. To see how an edit works, we asked for zero.
>
> Change Gross Margin Pct so it returns 0 when total net sales is zero. Keep the ratio-of-sums definition for other results.
>
> Quick updated the expression and validated it. It also warned that a 0 percent margin now looks the same as a real 0 percent margin, where net sales equal cost of goods sold. The blank had kept the zero-sales rows distinct from every other row. Figure 11 shows the result. The warning is a good example of what to read before you accept a change.
>
> Figure 11: After the edit, the Sample Packs row shows 0.0%
>
> If your policy is to show zero, you can give the finance partner that view and know what it hides, because Quick told you.
>
> You can rename a field too.
>
> Rename Gross Margin Pct to Gross Margin Percentage.
>
> Quick renamed the field everywhere it is used. The table column kept its own label, “Gross Margin %”, which Quick pointed out and offered to change. A field you create belongs to the analysis. It doesn’t change the underlying dataset, and it isn’t a certified metric for your organization.
>
> Some calculations belong to one view only. For those, ask for an expression inside the visual instead of a reusable field.
>
> In this table only, add a column that shows each row’s percent of total net sales. Keep this expression scoped to this visual.
>
> Quick added percentOfTotal(sum({net_sales}), []) to the table. The second argument, [], makes each row a share of the grand total. A calculation inside one visual can’t carry its own number format, so check the column’s format in the table settings. It also accepts only table-calculation functions, such as percent of total or a running total. Add a plain ratio, such as net sales per unit, as an analysis-level field instead. Figure 12 shows the field list after these changes: Gross Margin Percentage is there, and the percent-of-total column isn’t.
>
> Figure 12: The field list shows Gross Margin Percentage and no field for the percent-of-total column
>
> The merchandising lead can now see which subcategories drive sales without asking for another chart.
>
> Add a Highcharts visual
>
> Some views need a chart type that the standard visuals don’t offer. For those, ask for a Highcharts visual, and Quick writes the chart configuration and adds it to the sheet. The merchandising lead wants to see how each subcategory contributes to its category.
>
> Add a Highcharts treemap of net sales by category and subcategory to the Category detail sheet.
>
> Quick tested the chart with sample data, committed it, and described a labeled block for each category. It also asked us to check the chart against the real data. On the canvas, the subcategory tiles were sized correctly, but the category blocks were missing, so we said what we saw.
>
> In the treemap, I can’t see the categories. Group the subcategory tiles inside a labeled block for each category, and color the tiles by category.
>
> Quick acknowledged that its first description was wrong and rebuilt the chart, as Figure 13 shows. Each category is now a labeled, colored block, and the tile sizes match the dataset. Storage is the largest Household tile, at 314,897 in net sales, and Sample Packs has no tile because its net sales are zero.
>
> Figure 13: The Highcharts treemap groups subcategory tiles by category and sizes them by net sales
>
> The merchandising lead now sees each subcategory’s share of its category in one view. For a Highcharts visual, read the chart on the canvas, not only the reply.
>
> Add a sheet for a new audience
>
> After reviewing category detail, a leader asks for a shorter view. Adding a sheet works through the same conversation and extends the open analysis.
>
> Add an Executive summary sheet with net sales and units sold KPIs, a monthly net sales trend, and a category table that includes Gross Margin Percentage. Use the data already in this analysis.
>
> Quick added the sheet, as Figures 14 and 15 show. The net sales KPI is 2,271,567.01 and units sold is 341,298, which match the dataset totals. The category table reports Gross Margin %, with Personal Care at 48.7 percent and Pantry at 32.9 percent.
>
> Figure 14: The top of the Executive summary sheet, with the net sales and units sold KPIs above the monthly net sales trend
>
> Figure 15: The category table on the Executive summary sheet, with net sales, units sold, and gross margin by category
>
> Leadership gets one page, and its numbers reconcile with the detail sheets. The net sales KPI matches the Sales overview total, so the conversation stays on decisions, not on whose number is right.
>
> The new sheet has no filter controls, and Quick said so. Ask for them if the audience needs them.
>
> Apply the existing filters to this sheet.
>
> A summary sheet and a detail sheet shouldn’t disagree because one is filtered differently, so compare their numbers before you share.
>
> Tips for best results
>
> These tips help you get the results you expect when you create and edit analyses in chat.
>
> Start with “Create an analysis.” Looser phrasing, such as “supplier review”, can return an HTML page instead of a Quick Sight analysis.
>
> Define your measures. Say how to aggregate them and what zero or missing values should show.
>
> Ask for one change at a time. If an edit can’t go through, Quick leaves your analysis as it was and explains why.
>
> Ask Quick to place new fields and controls. Calculated fields don’t go onto visuals automatically, and new sheets start without filter controls.
>
> Check generated charts on the canvas. Quick tests a new visual before it commits it, but compare the result with what you asked for, as the treemap showed.
>
> Tell chat when you undo. Quick reads the saved analysis, not the analysis editor’s undo history.
>
> For best practices, considerations, and limitations, refer to the AWS Quick User Guide.
>
> Conclusion
>
> The category manager started with a question and ended with an analysis ready to share. Each stakeholder follow-up became a request in the same conversation instead of a detour into the analysis editor. In this post, we showed how to create an analysis in AWS Quick chat, refine it with the docked chat, and extend it with a new sheet. We checked each step on the canvas. Start with a dataset you know and a review you understand. Create the first draft, ask for one change at a time, and add a sheet when a new audience needs a different view.
>
> For more information, refer to Generating an analysis with natural language prompts in the AWS Quick User Guide. You can also read the earlier post, Generate dashboards from natural language prompts in AWS Quick.
>
> About the authors
>
> Alberto Alonso
>
> Alberto is a Generative AI Specialist Solutions Architect at Amazon Web Services, where he supports AWS Quick. He helps customers find where generative AI makes a real difference in their work. In his own work, he uses AWS Quick as a command center for his tools, specialist agents, and the enterprise systems he works with.
>
> Salim Khan
>
> Salim is a Senior Worldwide Generative AI Solutions Architect for AWS Quick at AWS. He has over 16 years of experience implementing enterprise business intelligence solutions. At AWS, Salim works with customers globally to design and implement AI-powered BI and generative AI capabilities on AWS Quick. Prior to AWS, he worked as a BI consultant across industry verticals including Automotive, Healthcare, Entertainment, Consumer, Publishing, and Financial Services, delivering business intelligence, data warehousing, data integration, and master data management solutions.
>
> Chris Yang
>
> Chris is a Senior Software Development Engineer on the AWS Quick team. He leads the effort to build the agents behind conversational analysis authoring in AWS Quick chat. These agents turn a plain-language request into a new analysis, an edit to an existing one, or an added sheet. He also develops the evaluation tools that measure how well the generated analyses work. He cares about making chat-based dashboard building dependable for everyday business users.
>
> Andrey Zubkov
>
> Andrey is a Senior Software Development Engineer on the AWS Quick team in Seattle. He works on AI-assisted analysis authoring and editing, with a focus on agent-generated visuals: building them, editing them, and evaluating their quality. In his more than 10 years at Amazon, he has led the technical direction for AWS Quick Sight pixel-perfect reports (PDF, Excel, CSV) and has worked on ML Insights, pivot tables, waterfall charts, and other visual types. He is passionate about making AWS Quick Sight reports and visuals fast and reliable.
>
> Aditya Singh
>
> Aditya is a Software Development Manager on the AWS Quick team in Seattle. He has nearly two decades of experience building enterprise software and leading engineering teams. At AWS, Aditya works on how business intelligence and AI come together in AWS Quick, from the customer experience to the architecture underneath. Prior to AWS, he led systems engineering at Verizon, building mission-critical network operations software for business users around the world. He is passionate about giving users the best experience: they describe what they need in plain words, the system does the work without asking them to know how, and every step stays visible.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。