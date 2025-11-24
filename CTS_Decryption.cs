using System;
using System.Security.Cryptography;
using System.Text;

class AES_CTS
{
    public static byte[] EncryptCTS(byte[] plaintext, byte[] key, byte[] iv)
    {
        using Aes aes = Aes.Create();
        aes.Mode = CipherMode.CBC;
        aes.Padding = PaddingMode.None;
        aes.Key = key;
        aes.IV = iv;

        int blockSize = aes.BlockSize / 8;

        // Якщо рівно кратно — це звичайний CBC
        if (plaintext.Length % blockSize == 0)
            return EncryptCBC(plaintext, aes);

        int fullBlocks = (plaintext.Length / blockSize);
        int lastBlockSize = plaintext.Length % blockSize;

        byte[] cbcPart = EncryptCBC(plaintext[..(fullBlocks * blockSize)], aes);

        byte[] lastPlain = new byte[blockSize];
        Array.Copy(plaintext, fullBlocks * blockSize, lastPlain, 0, lastBlockSize);

        byte[] lastCbcBlock = new byte[blockSize];
        Array.Copy(cbcPart, cbcPart.Length - blockSize, lastCbcBlock, 0, blockSize);

        // CTS: encrypt lastCbcBlock to get keystream
        byte[] keystream = EncryptBlock(lastCbcBlock, aes);

        byte[] stolen = new byte[blockSize];
        for (int i = 0; i < blockSize; i++)
            stolen[i] = (i < lastBlockSize) ? (byte)(lastPlain[i] ^ keystream[i]) : keystream[i];

        byte[] ciphertext = new byte[cbcPart.Length + lastBlockSize];
        Array.Copy(cbcPart, ciphertext, cbcPart.Length);
        Array.Copy(stolen, 0, ciphertext, cbcPart.Length, lastBlockSize);

        return ciphertext;
    }

    public static byte[] DecryptCTS(byte[] ciphertext, byte[] key, byte[] iv)
    {
        using Aes aes = Aes.Create();
        aes.Mode = CipherMode.CBC;
        aes.Padding = PaddingMode.None;
        aes.Key = key;
        aes.IV = iv;

        int blockSize = aes.BlockSize / 8;

        // Якщо рівно кратно — просто CBC
        if (ciphertext.Length % blockSize == 0)
            return DecryptCBC(ciphertext, aes);

        int lastBlockSize = ciphertext.Length % blockSize;
        int fullCBlocks = ciphertext.Length - lastBlockSize;

        byte[] cbcPart = ciphertext[..fullCBlocks];
        byte[] stolenPart = ciphertext[fullCBlocks..];

        byte[] cbcDecrypted = DecryptCBC(cbcPart, aes);

        byte[] lastCbcBlock = new byte[blockSize];
        Array.Copy(ciphertext, fullCBlocks - blockSize, lastCbcBlock, 0, blockSize);

        byte[] keystream = EncryptBlock(lastCbcBlock, aes);

        byte[] lastPlain = new byte[lastBlockSize];
        for (int i = 0; i < lastBlockSize; i++)
            lastPlain[i] = (byte)(stolenPart[i] ^ keystream[i]);

        byte[] plaintext = new byte[cbcDecrypted.Length + lastBlockSize];
        Array.Copy(cbcDecrypted, plaintext, cbcDecrypted.Length);
        Array.Copy(lastPlain, 0, plaintext, cbcDecrypted.Length, lastBlockSize);

        return plaintext;
    }

    private static byte[] EncryptCBC(byte[] input, Aes aes)
    {
        using var encryptor = aes.CreateEncryptor();
        return encryptor.TransformFinalBlock(input, 0, input.Length);
    }

    private static byte[] DecryptCBC(byte[] input, Aes aes)
    {
        using var decryptor = aes.CreateDecryptor();
        return decryptor.TransformFinalBlock(input, 0, input.Length);
    }

    private static byte[] EncryptBlock(byte[] block, Aes aes)
    {
        using var encryptor = aes.CreateEncryptor();
        return encryptor.TransformFinalBlock(block, 0, block.Length);
    }
}


class Program
{
    static void Main()
    {
        Aes aes = Aes.Create();
        aes.Key = new byte[32] {
            0x9f,0xbd,0xe6,0x4f,0xad,0xe1,0xf3,0x9d,
            0x5e,0x53,0x7f,0xbb,0x92,0x96,0x85,0x10,
            0x9f,0xbd,0xe6,0x4f,0xad,0xe1,0xf3,0x9d,
            0x5e,0x53,0x7f,0xbb,0x92,0x96,0x85,0x10 };

        aes.IV = new byte[] {
            0xd7,0xc9,0xc5,0xaf,0x7f,0xd1,0xe8,0x9e,
            0x83,0xbe,0x8c,0xa9,0xac,0x7e,0xd0,0x00 };

        string original = "Bondarchuk RE-51mp, CTS mode encryption!";

        Console.WriteLine("Original: " + original);

        byte[] encrypted = AES_CTS.EncryptCTS(Encoding.UTF8.GetBytes(original), aes.Key, aes.IV);
        Console.WriteLine("\nEncrypted (HEX): " + BitConverter.ToString(encrypted).Replace("-", ""));

        byte[] decrypted = AES_CTS.DecryptCTS(encrypted, aes.Key, aes.IV);
        Console.WriteLine("\nDecrypted: " + Encoding.UTF8.GetString(decrypted));
    }
}
