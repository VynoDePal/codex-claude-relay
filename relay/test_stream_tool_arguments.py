import json
import unittest

from gpu_vision import response_events


class StreamToolArgumentsTests(unittest.TestCase):
    def test_function_call_arguments_are_streamed(self):
        args = json.dumps({"code": "print(1)"})
        result = {"id": "resp_1", "object": "response", "status": "completed", "output": [
            {"type": "message", "id": "msg_1", "role": "assistant", "status": "completed",
             "content": [{"type": "output_text", "text": "Je lis le fichier."}]},
            {"type": "function_call", "id": "fc_1", "call_id": "c1", "name": "ipython",
             "arguments": args, "status": "completed"}]}
        events = [json.loads(frame[6:]) for frame in response_events(result)]
        kinds = [e["type"] for e in events]
        start = max(i for i, k in enumerate(kinds) if k == "response.output_item.added")
        self.assertEqual(kinds[start + 1:start + 4], ["response.function_call_arguments.delta",
                                                    "response.function_call_arguments.done",
                                                    "response.output_item.done"])
        self.assertEqual(events[start]["item"]["arguments"], "")
        self.assertEqual(events[start + 1]["delta"], args)
        self.assertEqual(events[start + 2]["arguments"], args)
        self.assertEqual({events[start + 1]["item_id"], events[start + 2]["item_id"]}, {"fc_1"})
        self.assertEqual({events[start + 1]["output_index"], events[start + 2]["output_index"]}, {1})
        self.assertEqual(events[start + 3]["item"]["arguments"], args)
        self.assertEqual([e["sequence_number"] for e in events], list(range(len(events))))
        self.assertEqual(kinds.count("response.function_call_arguments.delta"), 1)


if __name__ == "__main__":
    unittest.main()

