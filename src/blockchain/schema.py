from marshmallow import Schema, fields

class Peer(Schema):
    ip = fields.Str(required=True)
    port = fields.Int(required=True)
    last_seen = fields.Float(allow_none=True, load_default=None)

class Transaction(Schema):
    hash = fields.Str(allow_none=True, load_default=None)
    sender = fields.Str(required=True)
    receiver = fields.Str(required=True)
    signature = fields.Str(required=True)
    timestamp = fields.Int(required=True)
    amount = fields.Int(required=True)

class Block(Schema):
    height = fields.Int(required=True)
    transactions = fields.List(fields.Nested(Transaction))
    previous_hash = fields.Str(allow_none=True, load_default=None)
    nonce = fields.Str(required=True)
    target = fields.Str(required=True)
    timestamp = fields.Float(required=True)
    hash = fields.Str(required=True)

class Ping(Schema):
    block_height = fields.Int(required=True)
    peer_count = fields.Int(required=True)
    is_miner = fields.Bool(required=True)