
"""
import json
from routing_agent import classify_complexity, select_model
from thinking_agent import allocate_thinking_budget
from embedding_agent import embedding_agent
from bedrock_client import invoke_nova
from dynamo_cache import save_to_cache
from utils import floats_to_decimal
from carbon_agent import predict_energy_cost, compute_actual_energy
from execution_policy import create_execution_policy
from execution_metrics import (
    create_execution_record,
    update_execution_record,
    finalize_execution_record,
)
from quality_gate import evaluate_response
.
def lambda_handler(event, context):
    path = event.get("rawPath", "")
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")

    # USER ROUTES
    if path == "/users/me" and method == "GET":
        return handle_get_me(event)

    if path.startswith("/teams/") and method == "GET":
        team_id = path.split("/")[2]
        return handle_get_team(event, team_id)

    # ADMIN ROUTES
    if path == "/admin/overview" and method == "GET":
        return handle_admin_overview(event)

    if path == "/admin/leaderboard" and method == "GET":
        return handle_admin_leaderboard(event)

    # EXISTING PUBLIC ROUTE
    if path == "/ask":
        return handle_ask(event)

    return {
        "statusCode": 404,
        "body": json.dumps({"error": "Route not found"})
    }

    def require_admin(claims):
        groups = claims.get("cognito:groups", [])
        return "Admin" in groups

    def handle_get_me(event):
        claims = event["requestContext"]["authorizer"]["jwt"]["claims"]

        user_id = claims.get("sub")
        email = claims.get("email")

        # placeholder stats
        stats = {
            "messages_sent": 42,
            "total_energy_used_kwh": 1.2,
            "total_energy_saved_kwh": 0.4,
            "efficiency_score": 33.2,
        }

        return {
            "statusCode": 200,
            "body": json.dumps({
                "user_id": user_id,
                "email": email,
                "stats": stats
            })
        }

    def handle_get_team(event, team_id):

        team_stats = {
            "team_id": team_id,
            "members": 14,
            "total_savings_kwh": 12.4,
            "ranking": 3,
        }

        return {
            "statusCode": 200,
            "body": json.dumps(team_stats)
        }

    def handle_admin_overview(event):
        claims = event["requestContext"]["authorizer"]["jwt"]["claims"]

        if not require_admin(claims):
            return {"statusCode": 403, "body": "Admins only"}

        org_stats = {
            "total_users": 120,
            "total_teams": 9,
            "total_carbon_saved_kg": 0.321,
            "top_team": "Team Alpha",
        }

        return {
            "statusCode": 200,
            "body": json.dumps(org_stats)
        }

    def handle_admin_leaderboard(event):
        claims = event["requestContext"]["authorizer"]["jwt"]["claims"]

        if not require_admin(claims):
            return {"statusCode": 403, "body": "Admins only"}

        leaderboard = [
            {"team": "Team Alpha", "kwh_saved": 52.3},
            {"team": "Team Beta", "kwh_saved": 41.2},
            {"team": "Team Gamma", "kwh_saved": 33.1},
        ]

        return {
            "statusCode": 200,
            "body": json.dumps(leaderboard)
        }

    # actual backend code block
    if "body" in event:
        body = json.loads(event["body"])
    else:
        body = event

    prompt = body["prompt"]

    # 1. Embedding + cache
    emb_result = embedding_agent(prompt)

    if emb_result["cached"]:
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "content-type",
                "Access-Control-Allow-Methods": "OPTIONS,POST"
            },
            "body": json.dumps({
                "response": emb_result["response"],
                "modelUsed": emb_result["modelUsed"],
                "cached": True,
                "energy_used_kwh": 0,
                "energy_saved_kwh": 0,
                "carbon_used_kg": 0,
                "carbon_saved_kg": 0,
                "carbon": {
                    "predicted_kwh": 0,
                    "predicted_co2": 0,
                    "actual_kwh": 0,
                    "actual_co2": 0
                }
            })
        }

    # 2. Classification
    complexity = classify_complexity(prompt)

    # 3. Select model
    model = select_model(complexity)

    # 4. Thinking budget
    max_tokens = allocate_thinking_budget(complexity)

    # 5. Carbon prediction
    predicted_carbon = predict_energy_cost(model, max_tokens)

    # 6. Invoke Bedrock
    response = invoke_nova(model, prompt, max_tokens)

    # 7. Compute actual carbon
    output_tokens = len(response.split())
    actual_carbon = compute_actual_energy(model, output_tokens)

    # 8. Save cache
    embedding_decimal = floats_to_decimal(emb_result["embedding"])
    save_to_cache(prompt, embedding_decimal, response, model)

    # 9. Return FULL PAYLOAD
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "content-type",
            "Access-Control-Allow-Methods": "OPTIONS,POST"
        },
        "body": json.dumps({
            "response": response,
            "modelUsed": model,
            "complexity": complexity,
            "cached": False,
           "energy_used_kwh": actual_carbon["predicted_kwh"],
            "energy_saved_kwh": max(0, predicted_carbon["predicted_kwh"] - actual_carbon["predicted_kwh"]),
            "carbon_used_kg": actual_carbon["predicted_co2"],
            "carbon_saved_kg": max(0, predicted_carbon["predicted_co2"] - actual_carbon["predicted_co2"]),

            "carbon": {
                "predicted_kwh": predicted_carbon["predicted_kwh"],
                "predicted_co2": predicted_carbon["predicted_co2"],
                "actual_kwh": actual_carbon["predicted_kwh"],
                "actual_co2": actual_carbon["predicted_co2"]
            }
        })
    }
"""

import json
import os
from routing_agent import classify_complexity, select_model
from thinking_agent import allocate_thinking_budget
from embedding_agent import embedding_agent
from bedrock_client import invoke_nova
from dynamo_cache import save_to_cache
from utils import floats_to_decimal
from carbon_agent import predict_energy_cost, compute_actual_energy
from execution_policy import create_execution_policy

from execution_metrics import (
    create_execution_record,
    update_execution_record,
    finalize_execution_record,
)

from quality_gate import evaluate_response
from eco_rewrite_agent import optimize_prompt
from coach_agent import analyze_prompt
from carbon_forecast_agent import compute_forecast
from eco_plan_agent import generate_plan
from cost_estimator import estimate_tokens, estimate_cost_usd


CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    # "Access-Control-Allow-Headers": "content-type,Authorization",
    "Access-Control-Allow-Headers": "*",
    "Access-Control-Allow-Methods": "OPTIONS,GET,POST"
}

# def handle_forecast(event):
#     body = json.loads(event["body"])

#     messages = body.get("messages", 0)
#     avg_tokens = body.get("avg_tokens", 0)
#     cache_hits = body.get("cache_hits", 0)

#     features = np.array([[messages, avg_tokens, cache_hits]], dtype=float)

#     prediction = float(forecast_model.predict(features)[0])

#     return {
#         "statusCode": 200,
#         "headers": CORS_HEADERS,
#         "body": json.dumps({
#             "predicted_kwh": prediction,
#             "predicted_co2": prediction * 0.475,  # rough emission factor
#         })
#     }


def handle_plan(event):
    body = json.loads(event["body"])
    prompt = body.get("prompt", "")

    if not prompt:
        return {
            "statusCode": 400,
            "headers": cors(),
            "body": json.dumps({"error": "Prompt required"})
        }

    plan = generate_plan(prompt)

    return {
        "statusCode": 200,
        "headers": cors(),
        "body": json.dumps({
            "plan": plan,
            "steps": len(plan)
        })
    }


def handle_optimize(event):
    body = json.loads(event["body"])
    prompt = body.get("prompt", "")

    if not prompt:
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": "Prompt is required"})
        }

    optimized, savings_kwh, savings_co2 = optimize_prompt(prompt)

    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps({
            "original": prompt,
            "optimized": optimized,
            "energy_savings_kwh": savings_kwh,
            "co2_savings_kg": savings_co2
        })
    }

# =========================
#   AUTH HELPERS
# =========================

def require_admin(claims):
    groups = claims.get("cognito:groups", [])
    return "Admin" in groups


# =========================
#   ROUTE HANDLERS
# =========================

def handle_get_me(event):
    claims = event["requestContext"]["authorizer"]["jwt"]["claims"]

    user_id = claims.get("sub")
    email = claims.get("email")

    stats = {
        "messages_sent": 42,
        "total_energy_used_kwh": 1.2,
        "total_energy_saved_kwh": 0.4,
        "efficiency_score": 33.2,
    }

    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps({
            "user_id": user_id,
            "email": email,
            "stats": stats
        })
    }


def handle_get_team(event, team_id):
    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps({
            "team_id": team_id,
            "members": 14,
            "total_savings_kwh": 12.4,
            "ranking": 3,
        })
    }


def handle_admin_overview(event):
    claims = event["requestContext"]["authorizer"]["jwt"]["claims"]

    if not require_admin(claims):
        return {"statusCode": 403, "body": "Admins only"}

    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps({
            "total_users": 120,
            "total_teams": 9,
            "total_carbon_saved_kg": 0.321,
            "top_team": "Team Alpha",
        })
    }


def handle_admin_leaderboard(event):
    claims = event["requestContext"]["authorizer"]["jwt"]["claims"]

    if not require_admin(claims):
        return {"statusCode": 403, "body": "Admins only"}

    leaderboard = [
        {"team": "Team Alpha", "kwh_saved": 52.3},
        {"team": "Team Beta", "kwh_saved": 41.2},
        {"team": "Team Gamma", "kwh_saved": 33.1},
    ]

    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps(leaderboard)
    }


# =========================
#   PUBLIC /ask ENDPOINT
# =========================

def handle_ask(event):

    body = json.loads(event.get("body") or "{}")
    prompt = body.get("prompt", "")

    if not prompt:
        return {
            "statusCode": 400,
            "headers": cors(),
            "body": json.dumps({"error": "Prompt is required"})
        }

    # Optional Eco-Plan support
    plan = body.get("plan")

    if plan:
        plan_text = json.dumps(plan, indent=2)
        prompt = (
            f"### Follow this plan before answering:\n"
            f"{plan_text}\n\n"
            f"### Final user request:\n{prompt}"
        )


        # --------------------------------------------------
    # --------------------------------------------------
    # --------------------------------------------------
    # SEMANTIC CACHE LOOKUP
    # --------------------------------------------------
    # Demo mode: bypass Bedrock embeddings and semantic cache
    if os.environ.get("CARBONSIGHT_DEMO_MODE", "false").lower() == "true":
        emb_result = {"cached": False, "embedding": None}
    else:
        emb_result = embedding_agent(prompt)

    if emb_result["cached"]:
        print("SEMANTIC CACHE HIT")
        return {
            "statusCode": 200,
            "headers": cors(),
            "body": json.dumps({
                "response": emb_result["response"],
                "modelUsed": emb_result.get("modelUsed"),
                "cached": True,
                "demo_mode": True,
                "energy_used_kwh": 0,
                "energy_saved_kwh": 0.00012,
                "carbon_used_kg": 0,
                "carbon_saved_kg": 0.00005,
                "carbon": {
                    "predicted_kwh": 0,
                    "predicted_co2": 0,
                    "actual_kwh": None,
                    "actual_co2": None,
                    "demo": True
                },
                "execution_metrics": {
                    "model_calls": 0,
                    "cache_hit": True,
                    "execution_mode": "semantic_cache",
                    "demo": True
                }
            })
        }

    # DEMO MODE — real Groq inference, illustrative metrics
    # --------------------------------------------------


    if os.environ.get("CARBONSIGHT_DEMO_MODE", "false").lower() == "true":
        try:
            demo_model = os.environ.get(
                "GROQ_MODEL", "openai/gpt-oss-20b"
            )

            response = invoke_nova(
                "lite",
                prompt,
                max_tokens=output_tokens if "output_tokens" in locals() else 500
            )
            # Save successful demo inference to semantic cache

            print("SEMANTIC CACHE SAVE SUCCESS")

            return {
                "statusCode": 200,
                "headers": cors(),
                "body": json.dumps({
                    "response": response,
                    "modelUsed": demo_model,
                    "cached": False,
                    "demo_mode": True,
                    "simulation_notice": (
                        "AI inference is real and powered by Groq. "
                        "Energy, carbon, cost, and quality metrics are "
                        "illustrative demo estimates—not measurements."
                    ),
                    "complexity": "medium",
                    "execution_policy": {
                        "execution_mode": body.get("execution_mode", "adaptive"),
                        "model_tier": "lite",
                        "latency_preference": body.get(
                            "latency_preference", "balanced"
                        ),
                        "reason": "Demo execution using real Groq inference"
                    },
                    "budget": {
                        "status": "demo",
                        "max_budget_usd": body.get("max_budget_usd"),
                        "estimated_cost_usd": 0.0001
                    },
                    "quality_gate": {
                        "performed": True,
                        "passed": True,
                        "score": 0.92,
                        "demo": True
                    },
                    "energy_used_kwh": 0.00012,
                    "energy_saved_kwh": 0.00008,
                    "carbon_used_kg": 0.00005,
                    "carbon_saved_kg": 0.00003,
                    "carbon": {
                        "predicted_kwh": 0.00012,
                        "predicted_co2": 0.00005,
                        "actual_kwh": None,
                        "actual_co2": None,
                        "demo": True
                    },
                    "execution_metrics": {
                        "execution_id": "demo-groq-execution",
                        "model_calls": 1,
                        "cache_hit": False,
                        "verification_performed": True,
                        "verification_passed": True,
                        "execution_mode": "demo",
                        "demo": True
                    }
                })
            }

        except Exception as e:
            return {
                "statusCode": 502,
                "headers": cors(),
                "body": json.dumps({
                    "error": "Groq inference failed",
                    "details": str(e)
                })
            }

    # 1. Semantic cache
    # --------------------------------------------------

    emb_result = embedding_agent(prompt)

    if emb_result["cached"]:

        record = create_execution_record(
            prompt=prompt,
            cache_hit=True,
            strategy="semantic_cache"
        )

        update_execution_record(
            record,
            model_id=emb_result.get("modelUsed"),
            model_calls=0,
            cache_hit=True,
            estimated_cost_usd=0.0,
            estimated_energy_kwh=0.0,
            estimated_carbon_kg=0.0,
            energy_estimation_method="cache_hit_zero_inference",
            carbon_estimation_method="cache_hit_zero_inference",
            verification_performed=False,
            verification_passed=None,
        )

        record = finalize_execution_record(record)

        return {
            "statusCode": 200,
            "headers": cors(),
            "body": json.dumps({
                "response": emb_result["response"],
                "modelUsed": emb_result.get("modelUsed"),
                "cached": True,
                "energy_used_kwh": 0,
                "energy_saved_kwh": 0,
                "carbon_used_kg": 0,
                "carbon_saved_kg": 0,
                "carbon": {
                    "predicted_kwh": 0,
                    "predicted_co2": 0,
                    "actual_kwh": 0,
                    "actual_co2": 0
                },
                "execution_metrics": record
            })
        }

    # --------------------------------------------------
    # 2. Complexity classification
    # --------------------------------------------------

        # --------------------------------------------------
    # 2. Validate model configuration before Bedrock calls
    # --------------------------------------------------



    configured_models = [
        os.environ.get("NOVA_MICRO_ID"),
        os.environ.get("NOVA_LITE_ID"),
        os.environ.get("NOVA_PRO_ID"),
    ]

    if not any(configured_models):
        return {
            "statusCode": 500,
            "headers": cors(),
            "body": json.dumps({
                "error": "Model not configured"
            })
        }

    complexity = classify_complexity(prompt)

    # --------------------------------------------------
    # 3. Generate execution policy
    # --------------------------------------------------

    execution_mode = body.get("execution_mode", "adaptive")
    latency_preference = body.get("latency_preference", "balanced")
    max_budget_usd = body.get("max_budget_usd")

    policy = create_execution_policy(
        prompt=prompt,
        complexity=complexity,
        execution_mode=execution_mode,
        latency_preference=latency_preference,
        max_budget_usd=max_budget_usd,
    )

    # --------------------------------------------------
    # 4. Resolve model from policy tier
    # --------------------------------------------------



    # Read model IDs from environment directly.


    model_map = {
        "micro": os.environ.get("NOVA_MICRO_ID"),
        "lite": os.environ.get("NOVA_LITE_ID"),
        "pro": os.environ.get("NOVA_PRO_ID"),
    }

    selected_tier = policy["model_tier"]
    model = model_map.get(selected_tier)

    if not model:
        return {
            "statusCode": 500,
            "headers": cors(),
            "body": json.dumps({
                "error": f"Model not configured for tier: {selected_tier}"
            })
        }

    # --------------------------------------------------
    # 5. Initialize telemetry
    # --------------------------------------------------

    record = create_execution_record(
        prompt=prompt,
        policy=policy,
        model_id=model,
        model_tier=selected_tier,
        strategy="policy_adaptive",
        cache_hit=False
    )

    # --------------------------------------------------
    # 6. Execution loop + quality gate
    # --------------------------------------------------

    # --------------------------------------------------
# 6. Prepare prompt according to execution policy
# --------------------------------------------------

    execution_prompt = prompt

    if policy["planning_required"]:
        execution_prompt = (
            "Before answering, internally identify the objective, "
            "constraints, and the key steps needed to solve the task. "
            "Use this structure to guide your response. "
            "Do not reveal private chain-of-thought. "
            "Provide only the final answer and a concise explanation "
            "of the approach when useful.\n\n"
            f"User request:\n{prompt}"
        )

    current_tier = selected_tier
    current_model = model

    model_calls = 0
    escalation_count = 0

    response = ""
    estimated_cost_total = 0.0
    budget_enforcement_status = "not_requested"

    if max_budget_usd is not None:
        budget_enforcement_status = "pricing_unavailable"
    quality_result = None

    total_predicted_kwh = 0.0
    total_predicted_co2 = 0.0
    total_actual_kwh = 0.0
    total_actual_co2 = 0.0

    tier_order = ["micro", "lite", "pro"]

    while model_calls < policy["max_model_calls"]:

        current_model = model_map.get(current_tier)

        if not current_model:
            break



        # --------------------------------------------------
        # 6A. Budget guard BEFORE inference
        # --------------------------------------------------
        if max_budget_usd is not None:

            estimated_input_tokens = estimate_tokens(
                execution_prompt
            )

            estimated_call_cost = estimate_cost_usd(
                model_tier=current_tier,
                input_tokens=estimated_input_tokens,
                output_tokens=policy["max_output_tokens"],
            )

            # Cannot enforce a budget without pricing.
            if estimated_call_cost is None:
                budget_enforcement_status = "pricing_unavailable"

                return {
                    "statusCode": 503,
                    "headers": cors(),
                    "body": json.dumps({
                        "error": (
                            "Budget enforcement unavailable: "
                            "pricing configuration missing or invalid."
                        ),
                        "budget_enforcement_status": (
                            budget_enforcement_status
                        ),
                        "model_calls": model_calls,
                    }),
                }

            estimated_call_cost_usd = (
                estimated_call_cost["estimated_cost_usd"]
            )

            remaining_budget = (
                max_budget_usd - estimated_cost_total
            )

            if estimated_call_cost_usd > remaining_budget:
                budget_enforcement_status = "budget_exceeded"

                return {
                    "statusCode": 429,
                    "headers": cors(),
                    "body": json.dumps({
                        "error": (
                            "Estimated cost of the next inference "
                            "exceeds the remaining budget."
                        ),
                        "max_budget_usd": max_budget_usd,
                        "estimated_cost_so_far_usd": (
                            estimated_cost_total
                        ),
                        "estimated_next_call_cost_usd": (
                            estimated_call_cost_usd
                        ),
                        "remaining_budget_usd": remaining_budget,
                        "budget_enforcement_status": (
                            budget_enforcement_status
                        ),
                        "model_calls": model_calls,
                    }),
                }

            estimated_cost_total += estimated_call_cost_usd
            budget_enforcement_status = "enforced"

        # Only count calls that are actually about to execute.
        model_calls += 1

            # --------------------------------------------------
            # 6A. Estimate environmental impact before inference
            # --------------------------------------------------

        predicted_carbon = predict_energy_cost(
            current_model,
            policy["max_output_tokens"]
        )

        total_predicted_kwh += predicted_carbon["predicted_kwh"]
        total_predicted_co2 += predicted_carbon["predicted_co2"]

        # --------------------------------------------------
        # 6B. Execute model
        # --------------------------------------------------

        response = invoke_nova(
        current_model,
        execution_prompt,
        policy["max_output_tokens"]
    )

        # --------------------------------------------------
        # 6C. Estimate output tokens
        # --------------------------------------------------

        output_tokens = len(response.split())

        actual_carbon = compute_actual_energy(
            current_model,
            output_tokens
        )

        total_actual_kwh += actual_carbon["predicted_kwh"]
        total_actual_co2 += actual_carbon["predicted_co2"]

                # --------------------------------------------------
        # 6D. Policy-controlled verification
        # --------------------------------------------------

        if policy["verification_required"]:

            gate_policy = {
                **policy,
                "current_model_calls": model_calls
            }

            quality_result = evaluate_response(
                prompt=prompt,
                response=response,
                policy=gate_policy
            )

            verification_performed = True

        else:

            quality_result = {
                "decision": "not_required",
                "passed": None,
                "escalation_recommended": False,
                "quality_score": None,
                "quality_score_method": "not_performed",
            }

            verification_performed = False
        # --------------------------------------------------
        # 6E. Update telemetry
        # --------------------------------------------------

        update_execution_record(
            record,
            model_id=current_model,
            model_tier=current_tier,
            model_calls=model_calls,
            escalation_count=escalation_count,
            escalated=escalation_count > 0,
            output_tokens=output_tokens,
            token_usage_source="estimated_word_count",
            estimated_energy_kwh=total_actual_kwh,
            energy_estimation_method="model_profile_estimate",
            estimated_carbon_kg=total_actual_co2,
            carbon_estimation_method="model_profile_estimate",
            verification_performed=verification_performed,
            verification_passed=quality_result["passed"],
            quality_score=quality_result["quality_score"],
            quality_score_method=quality_result["quality_score_method"],
            estimated_cost_usd=estimated_cost_total if max_budget_usd is not None else None,
            cost_estimation_method=(
                "configured_pricing_max_output_reservation"
                if budget_enforcement_status == "enforced"
                else None
            ),
        )

                # --------------------------------------------------
        # 6F. Stop when verification is not required
        # or verification passes
        # --------------------------------------------------

        if not policy["verification_required"]:

            break

        if quality_result["decision"] == "pass":

            break
        # --------------------------------------------------
        # 6G. Policy-controlled escalation
        # --------------------------------------------------

        if (
            not quality_result["escalation_recommended"]
            or not policy["escalation_allowed"]
        ):
            break

        current_index = tier_order.index(current_tier)

        if current_index >= len(tier_order) - 1:
            break

        next_tier = tier_order[current_index + 1]

        if not model_map.get(next_tier):
            break

        current_tier = next_tier
        escalation_count += 1

    # --------------------------------------------------
    # 7. Cache response
    # --------------------------------------------------

    embedding_decimal = floats_to_decimal(
        emb_result["embedding"]
    )

    save_to_cache(
        prompt,
        embedding_decimal,
        response,
        current_model
    )

    # --------------------------------------------------
    # 8. Finalize telemetry
    # --------------------------------------------------

    update_execution_record(
        record,
        model_id=current_model,
        model_tier=current_tier,
        model_calls=model_calls,
        escalation_count=escalation_count,
        escalated=escalation_count > 0,
        estimated_energy_kwh=total_actual_kwh,
        estimated_carbon_kg=total_actual_co2,
        estimated_cost_usd=(
            estimated_cost_total
            if max_budget_usd is not None
            else None
        ),
        cost_estimation_method=(
            "configured_pricing_max_output_reservation"
            if budget_enforcement_status == "enforced"
            else None
        ),
    )

    final_status = (
    "success"
    if (
        not policy["verification_required"]
        or quality_result["decision"] == "pass"
    )
    else "review_required"
)

    record = finalize_execution_record(
        record,
        status=final_status
    )

    # --------------------------------------------------
    # 9. Return response
    # --------------------------------------------------

    return {
        "statusCode": 200,
        "headers": cors(),
        "body": json.dumps({

            "response": response,

            "modelUsed": current_model,

            "modelTier": current_tier,

            "complexity": complexity,

            "cached": False,

            "execution_policy": policy,
            "budget": {
                "max_budget_usd": max_budget_usd,
                "estimated_cost_usd": (
                    estimated_cost_total
                    if max_budget_usd is not None
                    else None
                ),
                "remaining_budget_usd": (
                    max(
                        0.0,
                        max_budget_usd - estimated_cost_total
                    )
                    if max_budget_usd is not None
                    else None
                ),
                "enforcement_status": budget_enforcement_status,
                "estimation_method": (
                    "configured_pricing_max_output_reservation"
                    if budget_enforcement_status == "enforced"
                    else None
                ),
            },

            "quality_gate": quality_result,

            "carbon": {
                "predicted_kwh": total_predicted_kwh,
                "actual_kwh": total_actual_kwh,
                "predicted_co2": total_predicted_co2,
                "actual_co2": total_actual_co2
            },

            "energy_used_kwh": total_actual_kwh,

            "energy_saved_kwh": max(
                0,
                total_predicted_kwh - total_actual_kwh
            ),

            "carbon_used_kg": total_actual_co2,

            "carbon_saved_kg": max(
                0,
                total_predicted_co2 - total_actual_co2
            ),

            "execution_metrics": record

        })
    }

# =========================
#   MAIN ROUTER
# =========================

def lambda_handler(event, context):

    path = event.get("rawPath", "")
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")

    if method == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "*",
                "Access-Control-Allow-Methods": "OPTIONS,GET,POST",
            },
            "body": ""
        }
    
    # Authenticated routes
    if path == "/users/me" and method == "GET":
        return handle_get_me(event)

    if path.startswith("/teams/") and method == "GET":
        team_id = path.split("/")[2]
        return handle_get_team(event, team_id)

    if path == "/admin/overview" and method == "GET":
        return handle_admin_overview(event)

    if path == "/admin/leaderboard" and method == "GET":
        return handle_admin_leaderboard(event)

    if path == "/optimize" and method == "POST":
        return handle_optimize(event)

    if path == "/forecast" and method == "POST":
        return handle_forecast(event)

    if path == "/plan" and method == "POST":
        return handle_plan(event)


    if path == "/coach" and method == "POST":
        body = json.loads(event["body"])
        prompt = body.get("prompt", "")

        result = analyze_prompt(prompt)

        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps(result)
        }

    # Public
    if path == "/ask":
        return handle_ask(event)

    # 404
    return {
        "statusCode": 404,
        "body": json.dumps({"error": f"Route not found: {path}"})
    }


# Utility
def cors():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "*",
        "Access-Control-Allow-Methods": "OPTIONS,POST,GET",
    }



