import re
import unicodedata

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import (
    FIXED_CHOICES,
    ReadingAttempt,
    ReadingQuestion,
    ReadingStudentAnswer,
    ReadingTest,
)


def build_question_snapshot(test, scope, passage=None, question_type=""):
    passages = list(test.passages.order_by("section_number", "pk"))
    if passage is not None:
        passages = [item for item in passages if item.pk == passage.pk]
    passage_ids = {item.pk for item in passages}

    question_query = (
        ReadingQuestion.objects.filter(test=test, passage_id__in=passage_ids)
        .select_related("passage")
        .prefetch_related("options")
        .order_by("question_number")
    )
    if question_type:
        question_query = question_query.filter(question_type=question_type)
    questions = list(question_query)
    used_passage_ids = {question.passage_id for question in questions}
    passage_snapshot = [
        {
            "id": item.pk,
            "number": item.section_number,
            "title": item.title,
            "body": item.body,
            "instructions": item.instructions,
        }
        for item in passages
        if item.pk in used_passage_ids
    ]

    question_snapshot = []
    for question in questions:
        options = [
            {"value": option.label, "text": option.text}
            for option in question.options.all()
        ]
        fixed_choices = list(FIXED_CHOICES.get(question.question_type, ()))
        question_snapshot.append(
            {
                "id": question.pk,
                "number": question.question_number,
                "passage_id": question.passage_id,
                "question_type": question.question_type,
                "question_type_label": question.get_question_type_display(),
                "question_text": question.question_text,
                "input_kind": question.input_kind,
                "options": options,
                "choices": fixed_choices,
                "correct_answers": list(question.correct_answers),
                "explanation": question.explanation,
                "word_limit": question.word_limit,
                "allow_multiple_answers": question.allow_multiple_answers,
            }
        )
    return {
        "scope": scope,
        "passages": passage_snapshot,
        "questions": question_snapshot,
    }


def normalize_answer(value):
    normalized = unicodedata.normalize("NFKC", value).casefold()
    normalized = normalized.replace("’", "'").replace("‘", "'")
    normalized = re.sub(r"[^\w\s]", " ", normalized, flags=re.UNICODE)
    return " ".join(normalized.split())


def validate_student_answer(question_data, values):
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        return None

    answers = [value.strip() for value in values if value.strip()]
    if not answers:
        return []
    if any(len(value) > 500 for value in answers):
        return None

    input_kind = question_data["input_kind"]
    if input_kind in ("radio", "select", "checkbox"):
        allowed = {
            option["value"]
            for option in question_data["options"]
        } | set(question_data["choices"])
        if any(value not in allowed for value in answers):
            return None
        if input_kind != "checkbox" and len(answers) != 1:
            return None
        if len(set(answers)) != len(answers):
            return None
        if input_kind == "checkbox" and not question_data["allow_multiple_answers"] and len(answers) > 1:
            return None
    else:
        if len(answers) != 1:
            return None
        if len(answers[0].split()) > question_data["word_limit"]:
            return None
    return answers


def answer_is_correct(question_data, answer):
    if not answer:
        return False
    normalized_answers = [normalize_answer(value) for value in answer]
    if len(normalized_answers) != len(set(normalized_answers)):
        return False
    correct_answers = question_data["correct_answers"]
    if question_data["allow_multiple_answers"]:
        return set(normalized_answers) == {
            normalize_answer(value) for value in correct_answers
        }
    if len(answer) != 1:
        return False
    submitted = normalized_answers[0]
    return any(submitted == normalize_answer(value) for value in correct_answers)


def _apply_submitted_answers(attempt, post_data):
    question_data_by_id = {
        str(item["id"]): item
        for item in attempt.question_snapshot["questions"]
    }
    questions_by_id = {
        question.pk: question
        for question in ReadingQuestion.objects.filter(
            pk__in=[int(question_id) for question_id in question_data_by_id]
        )
    }
    submitted_question_ids = {
        key[2:]
        for key in post_data.keys()
        if key.startswith("q-")
    }
    if not submitted_question_ids.issubset(question_data_by_id):
        raise ValidationError("Submitted answers contain an unknown question.")

    for question_id, question_data in question_data_by_id.items():
        field_name = f"q-{question_id}"
        if field_name not in post_data:
            continue
        values = post_data.getlist(field_name)
        cleaned = validate_student_answer(question_data, values)
        if cleaned is None:
            raise ValidationError(
                f"Answer for question {question_data['number']} is invalid."
            )
        question = questions_by_id.get(int(question_id))
        if question is None:
            continue
        existing = ReadingStudentAnswer.objects.filter(
            attempt=attempt,
            question=question,
        ).first()
        if not cleaned:
            if existing is not None:
                existing.delete()
            continue
        correct = answer_is_correct(question_data, cleaned)
        if existing is None:
            ReadingStudentAnswer.objects.create(
                attempt=attempt,
                question=question,
                answer=cleaned,
                is_correct=correct if attempt.submitted_at else None,
            )
        elif existing.answer != cleaned or (
            attempt.submitted_at and existing.is_correct != correct
        ):
            existing.answer = cleaned
            if attempt.submitted_at:
                existing.is_correct = correct
            existing.save(update_fields=("answer", "is_correct", "saved_at"))


def save_student_answer(attempt, question_id, values):
    if attempt.submitted_at or timezone.now() >= attempt.deadline_at:
        return "expired"
    question_data = next(
        (
            item
            for item in attempt.question_snapshot["questions"]
            if str(item["id"]) == str(question_id)
        ),
        None,
    )
    if question_data is None:
        return "invalid_question"
    cleaned = validate_student_answer(question_data, values)
    if cleaned is None:
        return "invalid_answer"

    question = ReadingQuestion.objects.filter(pk=question_id).first()
    if question is None:
        return "invalid_question"
    existing = ReadingStudentAnswer.objects.filter(
        attempt=attempt,
        question=question,
    ).first()
    if not cleaned:
        if existing is not None:
            existing.delete()
        return "saved"
    if existing is None:
        ReadingStudentAnswer.objects.create(
            attempt=attempt,
            question=question,
            answer=cleaned,
        )
    elif existing.answer != cleaned:
        existing.answer = cleaned
        existing.save(update_fields=("answer", "saved_at"))
    return "saved"


def _band_for_score(test_type, correct_count):
    from .models import ReadingBandConversion

    conversion = ReadingBandConversion.objects.filter(
        test_type=test_type,
        raw_score_min__lte=correct_count,
        raw_score_max__gte=correct_count,
    ).first()
    return conversion.band_score if conversion else None


def submit_attempt(attempt, post_data=None, auto_submitted=False):
    with transaction.atomic():
        attempt = ReadingAttempt.objects.select_for_update().get(pk=attempt.pk)
        if attempt.submitted_at:
            return attempt
        if post_data is not None and timezone.now() < attempt.deadline_at:
            _apply_submitted_answers(attempt, post_data)
        time_expired = timezone.now() >= attempt.deadline_at
        answers = {
            str(answer.question_id): answer
            for answer in ReadingStudentAnswer.objects.filter(
                attempt=attempt
            ).select_related("question")
        }
        correct_count = 0
        incorrect_count = 0
        unanswered_count = 0
        for question_data in attempt.question_snapshot["questions"]:
            answer_record = answers.get(str(question_data["id"]))
            if answer_record is None or not answer_record.answer:
                unanswered_count += 1
                continue
            is_correct = answer_is_correct(question_data, answer_record.answer)
            if answer_record.is_correct != is_correct:
                answer_record.is_correct = is_correct
                answer_record.save(update_fields=("is_correct",))
            if is_correct:
                correct_count += 1
            else:
                incorrect_count += 1

        attempt.correct_count = correct_count
        attempt.incorrect_count = incorrect_count
        attempt.unanswered_count = unanswered_count
        attempt.estimated_band = (
            _band_for_score(attempt.test.test_type, correct_count)
            if (
                attempt.scope == ReadingAttempt.Scope.FULL
                and attempt.test.test_format == ReadingTest.Format.FULL
                and attempt.total_questions == 40
            )
            else None
        )
        attempt.auto_submitted = auto_submitted or time_expired
        attempt.submitted_at = attempt.deadline_at if time_expired else timezone.now()
        attempt.save(
            update_fields=(
                "correct_count",
                "incorrect_count",
                "unanswered_count",
                "estimated_band",
                "auto_submitted",
                "submitted_at",
                "updated_at",
            )
        )
    return attempt


def result_review(attempt):
    student_answers = {
        answer.question_id: answer
        for answer in attempt.student_answers.select_related("question")
    }
    passages_by_id = {
        item["id"]: item
        for item in attempt.question_snapshot["passages"]
    }
    review = []
    for question_data in attempt.question_snapshot["questions"]:
        answer = student_answers.get(question_data["id"])
        review.append(
            {
                **question_data,
                "passage": passages_by_id.get(question_data["passage_id"], {}),
                "correct_answers_display": [
                    f"{option['value']}. {option['text']}"
                    for option in question_data["options"]
                    if option["value"] in question_data["correct_answers"]
                ]
                or question_data["correct_answers"],
                "student_answer": answer.answer if answer else [],
                "is_correct": answer.is_correct if answer else False,
                "answered": bool(answer and answer.answer),
            }
        )
    return review
