"""
Generate paper/main.pdf from the paper content using reportlab.
Run from the paper/ directory or from the repo root.
"""

import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Image, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG  = os.path.join(BASE, "paper", "figures")
OUT  = os.path.join(BASE, "paper", "main.pdf")

# ── styles ────────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

title_style = ParagraphStyle("Title", parent=styles["Normal"],
    fontSize=14, leading=18, spaceAfter=6, alignment=TA_CENTER, fontName="Helvetica-Bold")
author_style = ParagraphStyle("Author", parent=styles["Normal"],
    fontSize=11, leading=14, spaceAfter=2, alignment=TA_CENTER)
abstract_label = ParagraphStyle("AbsLabel", parent=styles["Normal"],
    fontSize=10, leading=13, fontName="Helvetica-Bold", alignment=TA_CENTER)
abstract_style = ParagraphStyle("Abstract", parent=styles["Normal"],
    fontSize=9.5, leading=13, leftIndent=1.5*cm, rightIndent=1.5*cm,
    spaceAfter=12, alignment=TA_JUSTIFY)
h1 = ParagraphStyle("H1", parent=styles["Normal"],
    fontSize=11, leading=14, fontName="Helvetica-Bold",
    spaceBefore=14, spaceAfter=4)
body = ParagraphStyle("Body", parent=styles["Normal"],
    fontSize=10, leading=14, spaceAfter=8, alignment=TA_JUSTIFY)
body_bold = ParagraphStyle("BodyBold", parent=body, fontName="Helvetica-Bold")
caption_style = ParagraphStyle("Caption", parent=styles["Normal"],
    fontSize=8.5, leading=11, spaceAfter=4, alignment=TA_CENTER,
    leftIndent=1*cm, rightIndent=1*cm)
footnote_style = ParagraphStyle("Footnote", parent=styles["Normal"],
    fontSize=8, leading=10, spaceAfter=4, leftIndent=0.5*cm, rightIndent=0.5*cm)
table_header_style = ParagraphStyle("TH", parent=styles["Normal"],
    fontSize=9, leading=11, fontName="Helvetica-Bold", alignment=TA_CENTER)
table_cell_style = ParagraphStyle("TC", parent=styles["Normal"],
    fontSize=9, leading=11, alignment=TA_CENTER)

def h(text):
    return Paragraph(text, h1)

def p(text):
    return Paragraph(text, body)

def sp(n=6):
    return Spacer(1, n)

# ── content ───────────────────────────────────────────────────────────────────
story = []

story.append(sp(20))
story.append(Paragraph(
    "AI-tool adoption and self-reported job satisfaction among professional "
    "software developers: a descriptive analysis of the Stack Overflow Annual "
    "Developer Survey",
    title_style))
story.append(sp(10))
story.append(Paragraph("Author One · Author Two", author_style))
story.append(Paragraph("Universidade Católica Portuguesa", author_style))
story.append(sp(16))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
story.append(sp(8))
story.append(Paragraph("Abstract", abstract_label))
story.append(sp(4))
story.append(Paragraph(
    "We use the Stack Overflow Annual Developer Survey to describe the relationship "
    "between professional developers' reported adoption of AI coding tools and their "
    "reported job satisfaction, controlling for years of professional experience and "
    "primary developer role. We document a small positive cross-sectional association: "
    "each step up the AI-use frequency ladder is associated with a 0.066-point increase "
    "in job satisfaction on a 0–10 scale (SE = 0.009, p < 0.001), from a sample of "
    "24,354 respondents after listwise deletion. The association is robust to adding "
    "developer-role fixed effects (β = 0.059, SE = 0.009) and to restricting the sample "
    "to those with more than five years of professional experience (β = 0.085, SE = 0.010). "
    "The analysis is descriptive: the survey is observational, selection into the survey "
    "is not random, and both AI-tool adoption and satisfaction are self-reported. "
    "This paper is a teaching artefact produced for a seminar on AI for research; "
    "it is not intended for publication.",
    abstract_style))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
story.append(sp(12))

# Introduction
story.append(h("1  Introduction"))
story.append(p(
    "The rapid diffusion of AI coding assistants—tools that autocomplete code, explain errors, "
    "and draft entire functions—has sparked debate about how they affect the experience of software "
    "development. Developers who adopt these tools report spending less time on repetitive tasks; "
    "whether that translates into greater job satisfaction is an open empirical question. Even a "
    "descriptive answer is useful: it would reveal whether positive narratives about AI productivity "
    "map onto self-reported wellbeing at scale, or whether the relationship is more ambiguous once "
    "we look beyond enthusiastic early adopters."))
story.append(p(
    "This paper is explicitly descriptive. The Stack Overflow Annual Developer Survey is large "
    "and carefully fielded, but it is observational and self-selected. We do not claim that AI "
    "tools cause higher satisfaction, and we cannot rule out that the association reflects a third "
    "variable—such as employer culture, role autonomy, or individual disposition—that drives both "
    "AI adoption and reported happiness at work. Our ambition is to document the cross-sectional "
    "pattern clearly, to quantify how much of the variance the association explains, and to be "
    "explicit about what the design does and does not allow us to conclude."))
story.append(p(
    "The contribution of this paper is pedagogical. It demonstrates the full pipeline of a small "
    "empirical project—data retrieval, exploratory analysis, regression, and write-up—using "
    "publicly available data and reproducible code. As a teaching artefact for a seminar on AI "
    "for research, it is intended to be read alongside the analysis script, the figure files, and "
    "the version-control history, not as a standalone research claim."))

# Data
story.append(h("2  Data"))
story.append(p(
    "We use the Stack Overflow Annual Developer Survey 2025, an annual self-administered web survey "
    "targeting the global developer community. The survey is promoted through Stack Overflow's "
    "website and social media channels; participation is voluntary and anonymous. The raw file "
    "contains 49,191 respondents across 172 variables covering demographics, professional background, "
    "technology use, and attitudes toward work."))
story.append(p(
    "Our analysis sample is constructed by retaining respondents who provided non-missing answers "
    "on three variables: (1) AI-tool use frequency (AISelect), (2) job satisfaction (JobSat), "
    "and (3) professional work experience (WorkExp). After listwise deletion the sample contains "
    "24,354 respondents—approximately 50% of the raw file—indicating substantial item non-response "
    "on at least one of these variables."))
story.append(p(
    "<b>AI-tool use</b> (AISelect) is measured with five ordered categories: 'No, and I don't plan to'; "
    "'No, but I plan to soon'; 'Yes, monthly or infrequently'; 'Yes, weekly'; and 'Yes, daily.' "
    "In the analysis frame, 50.6% of respondents report daily AI use, 17.5% weekly, 12.8% monthly "
    "or infrequently, 14.6% plan to use but haven't, and 4.6% report no current use and no plans to adopt."))
story.append(p(
    "<b>Job satisfaction</b> (JobSat) is a single-item self-report on a 0–10 numeric scale. "
    "The mean in the analysis frame is 7.22 (SD = 1.98, median = 8.0), indicating a left-skewed "
    "distribution with most respondents reporting moderate to high satisfaction."))
story.append(p(
    "<b>Professional work experience</b> (WorkExp) records the number of years of professional "
    "work experience. The mean is 13.6 years (SD = 10.1, median = 11.0 years), reflecting a broad "
    "range from recent graduates to seasoned professionals (Figure 2)."))

# Method
story.append(h("3  Method"))
story.append(p(
    "We estimate three ordinary least squares (OLS) regressions with job satisfaction as the outcome. "
    "The AI-use frequency variable is treated as a numeric scale from 0 ('No, don't plan to') to "
    "4 ('Daily'), imposing equal spacing between adjacent categories. This is a modelling "
    "simplification whose implications we note below."))
story.append(p(
    "<b>Model 1 (Baseline)</b> regresses job satisfaction on the numeric AI-use scale and years of "
    "professional work experience: JobSat = α + β₁·AIUse + β₂·WorkExp + ε"))
story.append(p(
    "<b>Model 2 (Role fixed effects)</b> adds indicator variables for each respondent's primary "
    "developer role (DevType), absorbing differences in average satisfaction across job categories "
    "and allowing the AI-use coefficient to be estimated within role."))
story.append(p(
    "<b>Model 3 (Senior subsample)</b> re-estimates Model 1 on the 18,341 respondents with more "
    "than five years of professional experience, checking whether the association among early-career "
    "respondents drives the full-sample result. All models are estimated on complete cases; "
    "the design is cross-sectional and none of our estimates can be interpreted as causal effects."))

# Results
story.append(h("4  Results"))
story.append(p(
    "Figure 1 shows mean job satisfaction by AI-use frequency. The pattern is broadly flat across "
    "the first four categories (means of 7.13, 7.12, 7.11, and 7.15 for the no-use, planning, "
    "monthly, and weekly groups, respectively) and rises modestly for daily users (mean = 7.30). "
    "The differences are small in absolute terms; the range of group means spans less than 0.2 "
    "points on the 0–10 scale."))
story.append(p(
    "Table 1 reports the three OLS models. In Model 1, each one-step increase in AI-use frequency "
    "is associated with a 0.066-point increase in job satisfaction (SE = 0.009, p < 0.001). Years "
    "of experience also enters positively (β = 0.023, SE = 0.001, p < 0.001). The model R² is "
    "0.014, indicating that the two predictors jointly explain only 1.4% of the variance in job "
    "satisfaction—a reminder that most variation in wellbeing is not captured by AI adoption or "
    "experience alone."))
story.append(p(
    "Adding developer-role fixed effects in Model 2 leaves the AI-use coefficient essentially "
    "unchanged (β = 0.059, SE = 0.009, p < 0.001), raising R² modestly to 0.022. This suggests "
    "that the association is not driven by certain developer roles being simultaneously more likely "
    "to adopt AI tools and to report higher satisfaction."))
story.append(p(
    "Model 3 restricts the sample to respondents with more than five years of professional "
    "experience (n = 18,341). The AI-use coefficient is 0.085 (SE = 0.010, p < 0.001), slightly "
    "larger than in the full sample. This rules out the concern that early-career respondents "
    "account for the pattern."))

# Regression table
table_data = [
    [Paragraph("", table_cell_style),
     Paragraph("Model 1\nBaseline", table_header_style),
     Paragraph("Model 2\n+ Role FE", table_header_style),
     Paragraph("Model 3\nSenior only", table_header_style)],
    [Paragraph("AI-use freq. (0–4)", table_cell_style),
     Paragraph("0.066", table_cell_style),
     Paragraph("0.059", table_cell_style),
     Paragraph("0.085", table_cell_style)],
    [Paragraph("  SE", table_cell_style),
     Paragraph("(0.009)", table_cell_style),
     Paragraph("(0.009)", table_cell_style),
     Paragraph("(0.010)", table_cell_style)],
    [Paragraph("  p-value", table_cell_style),
     Paragraph("<0.001", table_cell_style),
     Paragraph("<0.001", table_cell_style),
     Paragraph("<0.001", table_cell_style)],
    [Paragraph("Work experience (yrs)", table_cell_style),
     Paragraph("0.023", table_cell_style),
     Paragraph("0.021", table_cell_style),
     Paragraph("0.020", table_cell_style)],
    [Paragraph("  SE", table_cell_style),
     Paragraph("(0.001)", table_cell_style),
     Paragraph("(0.001)", table_cell_style),
     Paragraph("(0.002)", table_cell_style)],
    [Paragraph("Developer role FE", table_cell_style),
     Paragraph("No", table_cell_style),
     Paragraph("Yes", table_cell_style),
     Paragraph("No", table_cell_style)],
    [Paragraph("R²", table_cell_style),
     Paragraph("0.014", table_cell_style),
     Paragraph("0.022", table_cell_style),
     Paragraph("0.012", table_cell_style)],
    [Paragraph("N", table_cell_style),
     Paragraph("24,354", table_cell_style),
     Paragraph("24,354", table_cell_style),
     Paragraph("18,341", table_cell_style)],
]

col_widths = [5.5*cm, 3.5*cm, 3.5*cm, 3.5*cm]
tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
tbl.setStyle(TableStyle([
    ("BACKGROUND",  (0, 0), (-1, 0), colors.HexColor("#f0f0f0")),
    ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE",    (0, 0), (-1, -1), 9),
    ("TOPPADDING",  (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING",(0,0), (-1, -1), 4),
    ("LINEABOVE",   (0, 0), (-1, 0), 1, colors.black),
    ("LINEBELOW",   (0, 0), (-1, 0), 0.5, colors.grey),
    ("LINEBELOW",   (0, -1),(-1, -1), 1, colors.black),
    ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
    ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
]))

story.append(sp(8))
story.append(Paragraph("<b>Table 1.</b> OLS estimates: job satisfaction on AI-use frequency.", body))
story.append(sp(4))
story.append(tbl)
story.append(sp(4))
story.append(Paragraph(
    "Note: Outcome is job satisfaction (0–10 scale, mean = 7.22, SD = 1.98). "
    "AI-use frequency is treated as a numeric scale from 0 ('No, don't plan to adopt') "
    "to 4 ('Yes, daily'). Standard errors in parentheses. Model 3 restricts to respondents "
    "with more than five years of professional work experience. "
    "Source: Stack Overflow Annual Developer Survey 2025.",
    footnote_style))

story.append(sp(12))

# Figure 1
fig1_path = os.path.join(FIG, "fig1_satisfaction_by_ai_use.png")
if os.path.exists(fig1_path):
    story.append(KeepTogether([
        Image(fig1_path, width=14*cm, height=8.75*cm),
        sp(4),
        Paragraph(
            "<b>Figure 1.</b> Mean self-reported job satisfaction (0–10 scale) by AI-tool use "
            "frequency, Stack Overflow Annual Developer Survey 2025 (n = 24,354 after listwise "
            "deletion). Error bars show 95% confidence intervals for the group mean. Daily users "
            "score roughly 0.19 points higher on average than non-users.",
            caption_style),
    ]))

story.append(sp(10))

# Figure 2
fig2_path = os.path.join(FIG, "fig2_years_experience.png")
if os.path.exists(fig2_path):
    story.append(KeepTogether([
        Image(fig2_path, width=14*cm, height=8.75*cm),
        sp(4),
        Paragraph(
            "<b>Figure 2.</b> Distribution of years of professional work experience in the "
            "analysis frame (n = 24,354). The distribution is right-skewed, with a median of "
            "11 years and a mean of 13.6 years (SD = 10.1). Work experience enters all three "
            "regression models as a continuous control variable.",
            caption_style),
    ]))

story.append(sp(12))

# Limitations
story.append(h("5  Limitations"))
story.append(p(
    "This study has several important limitations that preclude causal interpretation."))
story.append(p(
    "<b>Non-random selection into the survey.</b> The Stack Overflow survey is opt-in and "
    "promoted through a single platform. Respondents are disproportionately engaged with "
    "English-language online developer communities, likely younger, and likely employed in "
    "certain geographies and industries. Results need not generalise to the global developer population."))
story.append(p(
    "<b>Self-reported AI adoption.</b> Whether a respondent describes their use as 'daily' or "
    "'weekly' depends on recall, interpretation of the question, and social desirability. "
    "Respondents who are enthusiastic about AI tools may be more likely to over-report use "
    "frequency and to report higher satisfaction independently, creating a spurious positive "
    "association even without any true relationship."))
story.append(p(
    "<b>Self-reported job satisfaction.</b> A single survey item on a 0–10 scale captures a "
    "broad, affectively loaded construct. Satisfaction at the moment of survey completion may "
    "differ from satisfaction averaged over the working year. Mood, recent events, and "
    "question-order effects can all introduce noise and bias."))
story.append(p(
    "<b>No instrument for AI-tool adoption.</b> The fundamental barrier to causal inference is "
    "that we cannot randomly assign AI-tool use. Respondents who choose to adopt AI tools likely "
    "differ from non-adopters on unobserved characteristics—including personality traits, "
    "openness to new technology, and employer culture—that are themselves associated with job "
    "satisfaction. Our design provides no lever to separate the correlation from a causal effect."))
story.append(p(
    "<b>Omitted variables.</b> Team culture, employer type, managerial support, and individual "
    "cognitive ability are all plausibly correlated with both AI-tool adoption and job "
    "satisfaction. Developers at well-resourced technology firms may have both higher access to "
    "AI tools and higher baseline satisfaction due to compensation and working conditions. "
    "Developer-role fixed effects absorb some of this variation but cannot account for "
    "within-role heterogeneity in employer quality or team culture."))
story.append(p(
    "<b>Cross-sectional design.</b> The survey records one observation per respondent at a "
    "single point in time. We cannot distinguish whether AI adoption precedes changes in "
    "satisfaction, whether more satisfied developers are more open to adopting new tools, or "
    "whether both are driven by a common cause. Longitudinal data with repeated observations "
    "before and after AI-tool adoption would be needed to address the direction of the association."))
story.append(p(
    "<b>Numeric treatment of an ordinal scale.</b> We treat the five-category AI-use variable as "
    "a numeric scale from 0 to 4, imposing equal spacing between adjacent categories. This is a "
    "simplification; an ordinal or categorical specification would be more conservative. In "
    "practice, the qualitative conclusions are unlikely to change, but the point estimates "
    "should not be over-interpreted."))

# Conclusion
story.append(h("6  Conclusion"))
story.append(p(
    "Using 24,354 respondents from the 2025 Stack Overflow Annual Developer Survey, we document "
    "a small, statistically significant positive association between AI-tool adoption frequency "
    "and self-reported job satisfaction. Each step up the five-point AI-use scale corresponds to "
    "a 0.066-point increase in satisfaction on a 0–10 scale (Model 1). The association is stable "
    "when developer-role fixed effects are added (Model 2, β = 0.059) and when the analysis is "
    "restricted to respondents with more than five years of experience (Model 3, β = 0.085). "
    "However, the models explain at most 2.2% of the variance in satisfaction, underscoring that "
    "AI adoption is a minor correlate of wellbeing in these data. We emphasise that the design is "
    "cross-sectional and the survey is self-selected; causal claims are not warranted."))
story.append(p(
    "This paper is a teaching artefact for a seminar on AI for research. Its purpose is to "
    "demonstrate—not to claim—what a short empirical paper built on AI-assisted analysis looks "
    "like: transparent data sourcing, reproducible figures and regression tables, explicit "
    "acknowledgement of design limitations, and version-controlled revisions. Readers wishing "
    "to improve on this analysis might consider panel data that track the same developers before "
    "and after AI-tool adoption, objective productivity measures to complement self-reports, or "
    "a natural experiment—such as the staggered rollout of AI coding tools within a firm—that "
    "would provide plausible exogenous variation in adoption."))

story.append(sp(6))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
story.append(sp(6))
story.append(Paragraph(
    "Stack Overflow. <i>Annual Developer Survey 2025</i>. "
    "https://survey.stackoverflow.co/. Licensed under ODbL 1.0 / DbCL 1.0.",
    footnote_style))

# ── build ─────────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUT,
    pagesize=A4,
    leftMargin=2.5*cm, rightMargin=2.5*cm,
    topMargin=2.5*cm, bottomMargin=2.5*cm,
    title="AI-tool adoption and job satisfaction — Stack Overflow 2025",
    author="Author One, Author Two",
)
doc.build(story)
print(f"PDF written to {OUT}")
