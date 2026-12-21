using System;
using System.Collections.Generic;

sealed class Garage
{
    private readonly HashSet<char> parked = new HashSet<char>();
    private int accepted, rejected, invalid;

    public void Apply(string command)
    {
        if (command.Length != 2 || (command[0] != '+' && command[0] != '-')
            || command[1] < 'A' || command[1] > 'Z')
        {
            invalid++;
            return;
        }
        bool changed = command[0] == '+'
            ? parked.Count < 3 && parked.Add(command[1])
            : parked.Remove(command[1]);
        if (changed) accepted++;
        else rejected++;
    }

    public static string Audit(string batch)
    {
        var garage = new Garage();
        foreach (var row in batch.Split(',')) garage.Apply(row);
        return string.Join(" ", garage.parked.Count, garage.accepted,
                           garage.rejected, garage.invalid);
    }

    static void Main(string[] args)
    {
        if (args.Length > 0 && args[0] == "--test")
        {
            var cases = new Dictionary<string,string>
            {
                {"+A,+B,-A", "1 3 0 0"},
                {"+A,+A,-Z", "1 1 2 0"},
                {"+A,+B,+C,+D,-B,+D", "3 5 1 0"},
                {"+a,,?,+AA,", "0 0 0 5"},
                {"-A,+B,-B,-B", "0 2 2 0"},
                {"+A,-A,+A", "1 3 0 0"},
                {"+A,+B,+C,-C,-C,+C", "3 5 1 0"},
                {"", "0 0 0 1"}
            };
            foreach (var item in cases)
                if (Audit(item.Key) != item.Value)
                    throw new Exception("Failed batch " + item.Key);
            Console.WriteLine("Passed " + cases.Count + " batches");
            return;
        }
        string line;
        while ((line = Console.ReadLine()) != null) Console.WriteLine(Audit(line));
    }
}
