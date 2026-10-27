"""Create a synthetic EVM prefix with hand-derived receipt/account observations.

This constructs state/proofs and signs transactions, but NEVER executes them to
obtain expected results. The ephemeral signing key is not saved. Exclusive writes
preserve checked-in fixture evidence. This is not Ethereum mainnet data.
"""
import json
import secrets
from pathlib import Path

import rlp
from eth.constants import BLANK_ROOT_HASH
from eth.db.account import AccountDB
from eth.db.atomic import AtomicDB
from eth.rlp.logs import Log
from eth.rlp.receipts import Receipt
from eth.vm.forks.london.blocks import LondonBlockHeader
from eth.vm.forks.london.transactions import LondonTransactionBuilder
from eth_hash.auto import keccak
from eth_keys import keys
from trie import HexaryTrie

from sandwich_verification.evaluation.report import digest, write_json


def header_rpc(header):
    result = dict(hash="0x"+header.hash.hex(), parentHash="0x"+header.parent_hash.hex(),
        sha3Uncles="0x"+header.uncles_hash.hex(), miner="0x"+header.coinbase.hex(),
        stateRoot="0x"+header.state_root.hex(), transactionsRoot="0x"+header.transaction_root.hex(),
        receiptsRoot="0x"+header.receipt_root.hex(), logsBloom="0x"+header.bloom.to_bytes(256,"big").hex(),
        difficulty=hex(header.difficulty), number=hex(header.block_number), gasLimit=hex(header.gas_limit),
        gasUsed=hex(header.gas_used), timestamp=hex(header.timestamp), extraData="0x"+header.extra_data.hex(),
        mixHash="0x"+header.mix_hash.hex(), nonce="0x"+header.nonce.hex(), baseFeePerGas=hex(header.base_fee_per_gas))
    return result


def build(destination, initial_nonce=0, envelope_type=0, contract_code=None):
    destination.mkdir(parents=True, exist_ok=False)
    db = AtomicDB()
    accounts = AccountDB(db)
    key = keys.PrivateKey(secrets.token_bytes(32))
    sender = key.public_key.to_canonical_address()
    contract, reverter, miner = [bytes([n])*20 for n in (0x22,0x33,0x44)]
    balance = 10**18
    accounts.set_balance(sender,balance)
    accounts.set_nonce(sender,initial_nonce)
    accounts.set_code(contract,contract_code if contract_code is not None else bytes.fromhex("60003560005560005460005260206000a000"))
    accounts.set_nonce(contract,1)
    accounts.set_storage(contract,0,7)
    accounts.set_code(reverter,bytes.fromhex("60006000fd"))
    accounts.set_nonce(reverter,1)
    accounts.persist()
    root = accounts.state_root
    parent = LondonBlockHeader(difficulty=1,block_number=13_000_000,gas_limit=30_000_000,
        timestamp=1_650_000_000,state_root=root,coinbase=miner,base_fee_per_gas=1)
    inputs = [bytes(31)+b"\x2a",bytes(32),b""]
    transactions=[]
    for nonce,(to,data,value) in enumerate([(contract,inputs[0],0),(contract,inputs[1],0),(reverter,inputs[2],123)]):
        fields=dict(nonce=nonce,gas=100_000,to=to,value=value,data=data)
        if envelope_type==0:
            unsigned=LondonTransactionBuilder.create_unsigned_transaction(**fields,gas_price=10)
            signed=unsigned.as_signed_transaction(key,chain_id=1)
        elif envelope_type==1:
            unsigned=LondonTransactionBuilder.new_unsigned_access_list_transaction(**fields,gas_price=10,chain_id=1,access_list=[])
            signed=unsigned.as_signed_transaction(key)
        elif envelope_type==2:
            unsigned=LondonTransactionBuilder.new_unsigned_dynamic_fee_transaction(**fields,max_priority_fee_per_gas=2,max_fee_per_gas=10,chain_id=1,access_list=[])
            signed=unsigned.as_signed_transaction(key)
        else:
            raise ValueError('Unsupported fixture envelope type')
        transactions.append(signed)
    # London gas accounting, derived by opcode schedule, not engine output:
    # first: intrinsic 21140 + execution 5758 = 26898;
    # second: intrinsic 21128 + execution 5758 - clear refund 4800 = 22086;
    # third: intrinsic 21000 + two PUSH1 (6), REVERT = 21006.
    gas=[26898,22086,21006]
    cumulative=[]
    total=0
    expected_receipts=[]
    for i,used in enumerate(gas):
        total+=used
        cumulative.append(total)
        logs=(Log(contract,(),inputs[i]),) if i<2 else ()
        expected_receipts.append(Receipt(state_root=b"\x01" if i<2 else b"",gas_used=total,logs=logs))
    tx_trie,receipt_trie=HexaryTrie({}),HexaryTrie({})
    bloom=0
    for i,(tx,receipt) in enumerate(zip(transactions,expected_receipts)):
        tx_trie[rlp.encode(i)]=tx.encode()
        receipt_trie[rlp.encode(i)]=(bytes([envelope_type]) if envelope_type else b'')+rlp.encode(receipt)
        bloom|=receipt.bloom
    header=LondonBlockHeader(difficulty=1,block_number=13_000_001,gas_limit=30_000_000,
        timestamp=parent.timestamp+13,state_root=BLANK_ROOT_HASH,parent_hash=parent.hash,
        coinbase=miner,base_fee_per_gas=1,gas_used=total,transaction_root=tx_trie.root_hash,
        receipt_root=receipt_trie.root_hash,bloom=bloom)
    block=header_rpc(header)
    block['transactions']=[]
    effective_gas_price=3 if envelope_type==2 else 10
    for i,tx in enumerate(transactions):
        item=dict(hash="0x"+tx.hash.hex(),transactionIndex=hex(i),
            blockHash=block['hash'],blockNumber=block['number'],type=hex(envelope_type),
            **{'from':"0x"+sender.hex()},to="0x"+tx.to.hex(),nonce=hex(tx.nonce),gas=hex(tx.gas),
            gasPrice=hex(effective_gas_price),value=hex(tx.value),input="0x"+tx.data.hex(),
            v=hex(tx.v if envelope_type==0 else tx.y_parity),r=hex(tx.r),s=hex(tx.s))
        if envelope_type:
            item.update(chainId='0x1',accessList=[])
        if envelope_type==2:
            item.update(maxPriorityFeePerGas='0x2',maxFeePerGas='0xa')
        block['transactions'].append(item)
    files={}
    def save(name,data):
        write_json(destination/name,data)
        files[name]=digest(destination/name)
    save('chain_id.json','0x1')
    save('block.json',block)
    save('parent.json',header_rpc(parent))
    save('resolved_case.json',dict(case_id='EVM01_storage_log_refund_revert',chain_id=1,
        block_hash=block['hash'],block_number=header.block_number,parent_hash='0x'+parent.hash.hex(),
        prefix_length=3,victim_tx='0x'+transactions[0].hash.hex(),scope_verified=False,hardfork='london'))
    for i,(tx,receipt) in enumerate(zip(transactions,expected_receipts)):
        save(f'raw_tx_{i:04d}.json','0x'+tx.encode().hex())
        save(f'prefix_receipt_{i:04d}.json',dict(transactionHash='0x'+tx.hash.hex(),
            transactionIndex=hex(i),blockHash=block['hash'],blockNumber=block['number'],
            status='0x1' if i<2 else '0x0',gasUsed=hex(gas[i]),cumulativeGasUsed=hex(cumulative[i]),
            logs=[dict(address='0x'+log.address.hex(),topics=[],data='0x'+log.data.hex()) for log in receipt.logs]))
    tag={'blockHash':'0x'+parent.hash.hex(),'requireCanonical':True}
    entries=[]
    trie=HexaryTrie(db,root_hash=root)
    for address in (sender,contract,reverter,miner):
        account=accounts._get_account(address)
        def account_proof(slots):
            storage_trie=HexaryTrie(db,root_hash=account.storage_root)
            return dict(address='0x'+address.hex(),balance=hex(account.balance),nonce=hex(account.nonce),
                codeHash='0x'+account.code_hash.hex(),storageHash='0x'+account.storage_root.hex(),
                accountProof=['0x'+rlp.encode(node).hex() for node in trie.get_proof(keccak(address))],
                storageProof=[dict(key=hex(slot),value=hex(accounts.get_storage(address,slot)),
                    proof=['0x'+rlp.encode(node).hex() for node in storage_trie.get_proof(keccak(slot.to_bytes(32,'big')))]) for slot in slots])
        entries.append(dict(method='eth_getProof',params=['0x'+address.hex(),[],tag],result=account_proof([])))
        if address==contract:
            entries.append(dict(method='eth_getProof',params=['0x'+address.hex(),['0x0'],tag],result=account_proof([0])))
        if address in (contract,reverter):
            entries.append(dict(method='eth_getCode',params=['0x'+address.hex(),tag],result='0x'+accounts.get_code(address).hex()))
    save('state-witness.json',dict(format='eip1186-cache-v1',parent_hash='0x'+parent.hash.hex(),
        parent_state_root='0x'+root.hex(),entries=entries))
    save('expected-balances.json',dict(source='Synthetic hand-derived gas/nonce/storage observations; not mainnet',
        after_transaction_index=2,accounts=[
            dict(address='0x'+sender.hex(),balance=hex(balance-total*effective_gas_price),nonce='0x3'),
            dict(address='0x'+miner.hex(),balance=hex(total*(effective_gas_price-1)),nonce='0x0'),
            dict(address='0x'+contract.hex(),balance='0x0',nonce='0x1',storage=[dict(key='0x0',value='0x0')]),
            dict(address='0x'+reverter.hex(),balance='0x0',nonce='0x1')]))
    write_json(destination/'manifest.json',dict(case_id='EVM01_storage_log_refund_revert',data_kind='SYNTHETIC_EVM',
        files=files,status='FIXTURE',source='Locally constructed EVM bytecode and hand-derived expectations',
        note='No PoW, no mainnet provenance, no private key saved. End-of-block state root is deliberately not an observation.'))
    return destination


if __name__=='__main__':
    destination=Path(__file__).resolve().parents[1]/'tests/fixtures/evm/bytecode-prefix'
    print(build(destination))
