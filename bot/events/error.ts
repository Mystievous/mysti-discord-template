import { Events } from "discord.js";

import { makeEvent } from "app/scripts/bot_structures/EventConfig";

// An `error` event with no listener may crash the whole bot, so log instead.
export default makeEvent({
  name: Events.Error,
  execute(_client, error) {
    console.error("[client] Error:", error);
  },
});
