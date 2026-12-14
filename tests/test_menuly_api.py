import base64
import json
import os
import unittest
from unittest.mock import patch, Mock
from flask import Flask
import menuly_api as api

class MenuTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.register_blueprint(api.api)
        self.client = app.test_client()
        self.pic = base64.b64encode(b'\xff\xd8\xfftest\xff\xd9').decode()
        api.QUOTAS.clear()
        env = patch.dict(os.environ, OPENAI_API_KEY="not-a-real-key")
        env.start()
        self.addCleanup(env.stop)

    def post(self, task, body):
        return self.client.post('/menuly/api/v1/'+task, json=body)

    def test_transaction_required(self):
        self.assertEqual(self.post('scan', {}).status_code, 401)
        self.assertEqual(self.client.post('/menuly/api/v1/scan', headers={'Authorization':'Bearer invalid'},json={}).status_code,401)

    @patch('menuly_api.identity', return_value=b'test')
    @patch('menuly_api.requests.post')
    def test_tasks(self, post, identity):
        for task, data, answer in [
            ('scan',dict(images=[self.pic]),dict(courses=[])),
            ('translate',dict(items=['Hola'],language='en'),dict(translations=['Hello'])),
            ('verify',dict(images=[self.pic],name='Soup'),dict(match=True)),
            ('match',dict(images=[self.pic],dishes=['Soup']),dict(matches=[]))]:
            post.return_value = Mock(status_code=200)
            post.return_value.json.return_value = dict(choices=[dict(finish_reason='stop',message=dict(content=json.dumps(answer)))])
            res=self.post(task,{**data,'model':'untrusted','prompt':'arbitrary'})
            self.assertEqual(res.get_json(),answer)
            sent=post.call_args.kwargs['json']
            self.assertEqual(sent['model'],'gpt-5.4-nano')
            self.assertNotIn('arbitrary',str(sent))
            self.assertTrue(sent['response_format']['json_schema']['strict'])
            self.assertFalse(sent['store'])
            self.assertEqual(res.headers['Cache-Control'],'no-store')

    @patch('menuly_api.identity', return_value=b'test')
    @patch('menuly_api.requests.post')
    def test_limits(self, post, identity):
        self.assertEqual(self.post('scan',dict(images=['https://example.com'])).status_code,400)
        self.assertEqual(self.post('translate',dict(language='invalid',items=['text'])).status_code,400)
        post.assert_not_called()
        post.return_value = Mock(status_code=429)
        self.assertEqual(self.post('scan',dict(accurate=True,images=[self.pic])).status_code,429)
        self.assertEqual(post.call_args.kwargs['json']['model'],'gpt-5.4-mini')
        post.return_value = Mock(status_code=200)
        post.return_value.json.return_value = {'choices':[{'finish_reason':'length'}]}
        self.assertEqual(self.post('scan',dict(images=[self.pic])).status_code,413)
        api.reserve(b'test',92)
        self.assertEqual(self.post('scan',dict(images=[self.pic])).status_code,429)
        self.assertEqual(post.call_count,2)
