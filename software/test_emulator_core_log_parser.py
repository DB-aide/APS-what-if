import unittest

from emulator_core import (
    _parse_aaps4_result,
    _parse_kotlin_data_class,
    _parse_kotlin_iob_array,
)


class KotlinLogParserTests(unittest.TestCase):
    def test_parses_nested_iob_records(self):
        records = _parse_kotlin_iob_array(
            'IOB data: IobTotal(time=1000, iob=1.2, activity=0.01, '
            'iobWithZeroTemp=IobTotal(time=1000, iob=1.0, activity=0.01)), '
            'IobTotal(time=2000, iob=1.1, activity=0.02)'
        )

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]['iobWithZeroTemp']['iob'], 1.0)
        self.assertEqual(records[1]['time'], 2000)

    def test_parses_data_class_values_and_commas(self):
        profile = _parse_kotlin_data_class(
            'OapsProfile(sens=27.0, out_units=mmol/L, exercise_mode=true)'
        )

        self.assertEqual(profile, {
            'sens': 27.0,
            'out_units': 'mmol/L',
            'exercise_mode': True,
        })

    def test_normalizes_result_timestamps_and_nullable_fields(self):
        result = _parse_aaps4_result(
            'Result: RT(algorithm=SMB, timestamp=0, deliverAt=0, rate=null, '
            'carbsReq=null, carbsReqWithin=null, variable_sens=null, '
            'reason=COB: 0, Dev: 1,2, duration=null, '
            'predBGs=Predictions(IOB=[100, 101], ZT=[100], COB=null, UAM=null))'
        )

        self.assertEqual(result['timestamp'], '1970-01-01T00:00:00.000Z')
        self.assertEqual(result['deliverAt'], '1970-01-01T00:00:00.000Z')
        self.assertEqual(result['reason'], 'COB: 0, Dev: 1,2')
        self.assertNotIn('rate', result)
        self.assertNotIn('carbsReq', result)
        self.assertNotIn('variable_sens', result)
        self.assertEqual(result['predBGs'], {'IOB': [100, 101], 'ZT': [100]})


if __name__ == '__main__':
    unittest.main()
