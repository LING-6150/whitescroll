"""Shared criteria for a lesson page and a blind reading of one passage."""

SELECTION_SCOPE = (
    "For a selection, distinguish reporting what the source explicitly identifies "
    "from independently applying a property to the items in the source. In a report "
    "use only the attributed relation and its direction. For classification consider "
    "every eligible occurrence in the stated domain, including items outside that "
    "relation. Quoting material alone does not choose the task. A request for a "
    "unique choice requires exactly one eligible item. An invitation to choose any "
    "one allows several. Never infer a restriction from the answer key.")

REQUIREMENTS = {
    "selection": (SELECTION_SCOPE +
        " Reject a prompt if two reasonable readings lead to different answers "
        "and the wording fails to distinguish them. Check only the public question."),
    "goal": "Address the assigned concept and teaching purpose without a computed result.",
    "givens": "Preserve the original givens. A stated hypothetical applies only within its scenario.",
    "conditions": (
        "Check substantive task restrictions due on this page, including required activities "
        "and fixed assumptions. Exclude all presentation length, brevity, repetition of "
        "wording and disclosure to learners. These have dedicated reviewers."),
    "units": "Preserve units and scales.",
    "brevity": (
        "Apply requested length limits to what the learner experiences. For a general request "
        "for brevity, allow a short cue and concise explanation per required step. A caption "
        "and its spoken version are one teaching point. Respect explicit counts and limits. "
        "For a qualitative limit, check each contribution for unnecessary digressions, "
        "repeated explanations or extra tasks. Identify the actual excess when flagging "
        "a passage. The number of required fields alone does not show excess."),
    "redundancy": (
        "Use the whole page to judge unnecessary repetition, detours or extra tasks "
        "when the request calls for concise presentation. Allow recall of earlier "
        "material and purposeful reinforcement. A short caption and the spoken version "
        "of its question serve one purpose. The notes field summarizes the main idea. "
        "A concise summary is appropriate even if every point appears in the steps. "
        "Explanations in answers support the learner. Overlap between these required "
        "roles and the possibility of a terser synonym do not establish excess. "
        "For subjective brevity, cite a specific unnecessary clause, repeated explanation "
        "or digression within the nominated field. Preserve qualifications and reasons. "
        "Match when no concision request applies or each field serves its role concisely."),
    "novelty": (
        "Require a new application, inference, prediction or explanation and a distinct final "
        "quiz compared with earlier quizzes. A different instance requiring a fresh application "
        "can qualify. Recall cards may revisit earlier material in accordance with purpose. "
        "A restated final quiz or merely changing headings does not qualify."),
    "leakage": (
        "Identify what the learner must supply. Flag a prompt that states that result or "
        "only asks the learner to repeat a supplied input. Distinguish the material to "
        "analyze from the requested conclusion. For a request to explain an observation, "
        "the observation is a premise. Test whether the prompt also reveals the reason. "
        "For a selection, test whether it identifies the correct choice. A recall caption "
        "and its speech are one prompt. Check them together. If one supplies the "
        "answer requested by the other, cite the wording that supplies it. A shorter "
        "caption may omit context while keeping the same unknown. Facts and the final "
        "key are revealed later."),
    "factual": (
        "Test claims and implied premises. Reject false claims and assumed uniqueness when "
        "another answer satisfies the same question. An open choice can admit alternatives. "
        "Judge each question on its own wording. " + SELECTION_SCOPE),
}


# The disclosure reader cannot see the keys. Length is a separate assignment
# so the reader can consider the whole presentation without judging its claims.
PRESENTATION = {"lessonPrompts": "leakage", "lessonLength": "brevity",
                "lessonRedundancy": "redundancy"}
PAGE_REQUIREMENTS = {k:v for k,v in REQUIREMENTS.items() if k not in PRESENTATION.values() and k != "selection"}


def page_instructions():
    return ("Evaluate each requirement separately. Assign a defect to its specific requirement "
            "only. Use conditions for remaining restrictions. Match inapplicable requirements. "
            "Separate readers check length, redundancy and answers disclosed in prompts. "
            "Leave those decisions to them. The quiz answer "
            "and recall facts here are hidden keys. Check them for accuracy. "
            "The question field is the final quiz. In steps, say is speech, label is its "
            "caption and fact is the explanation or later answer.\n" +
            "\n".join(f"{key}: {rule}" for key, rule in PAGE_REQUIREMENTS.items()) + "\n")
