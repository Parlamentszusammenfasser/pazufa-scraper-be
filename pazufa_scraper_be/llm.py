"""Adds what we need to know about costs to the LLM connector of the corelib."""

import logging
from typing import Self

import litellm
from pazufa_corelib.llm import LLMConnector as _LLMConnector

logger = logging.getLogger(__name__)


class LLMConnector(_LLMConnector):
    """Notices responses without costs. The original one ignores them, so its sum could be too low without anybody noticing."""

    def __init__(self: Self, model: str, api_key: str, timeout_seconds: float) -> None:
        """Initialize the connector, see the original one for the arguments."""
        super().__init__(model=model, api_key=api_key, timeout_seconds=timeout_seconds)
        self._has_unknown_costs = False

    @property
    def total_cost_usd(self: Self) -> float | None:
        """Costs of all responses. 0 if there was none, and None if the costs of at least one are unknown."""
        return None if self._has_unknown_costs else self.cost_usd or 0.0

    def _count_response(self: Self, response: object) -> None:
        """Count tokens and costs. Called for every response, also for those that are repeated because they are invalid."""
        previous_cost, self.cost_usd = self.cost_usd, None
        prompt_tokens, completion_tokens = self.prompt_tokens, self.completion_tokens
        super()._count_response(response)

        cost = self.cost_usd
        if cost is None:
            cost = self._estimate_cost(prompt_tokens=self.prompt_tokens - prompt_tokens, completion_tokens=self.completion_tokens - completion_tokens)

        if cost is None:
            self.cost_usd = previous_cost
            if not self._has_unknown_costs:
                logger.warning("The provider did not report the costs of %s, and its price is unknown. There is no metric for them in this run.", self.model)

            self._has_unknown_costs = True
            return

        self.cost_usd = (previous_cost or 0.0) + cost

    def _estimate_cost(self: Self, prompt_tokens: int, completion_tokens: int) -> float | None:
        """Calculate the costs from the price list of litellm. Returns None if it does not know the model or if there are no tokens."""
        if not prompt_tokens and not completion_tokens:
            return None

        try:
            return sum(litellm.cost_per_token(model=self.model, prompt_tokens=prompt_tokens, completion_tokens=completion_tokens))

        # NOTE: An unknown model is a plain Exception.
        except Exception:  # noqa: BLE001
            return None
